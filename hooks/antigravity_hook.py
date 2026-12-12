#!/usr/bin/env python3
"""Google Antigravity lifecycle hook for Unsaid (PreInvocation & PreToolUse)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

# Ensure sibling `unsaid` package is importable regardless of cwd.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from unsaid.brief import format_data_block, format_intent_brief, format_reply_brief  # noqa: E402
from unsaid.detector import analyze_prompt  # noqa: E402
from unsaid.ledger import Ledger, default_db_path, project_namespace  # noqa: E402

_RISKY_TOOL_HINTS = ("run_command", "write_file", "edit_file", "bash", "shell", "delete", "deploy")


def process_event(
    payload: Dict[str, Any], ledger: Optional[Ledger] = None,
    emit: Optional[Callable[[Dict[str, Any]], None]] = None,
) -> Dict[str, Any]:
    """Process one Antigravity camelCase hook payload and return strict protojson response."""
    event = str(payload.get("hookEventName") or "")
    owns_ledger = ledger is None
    active_ledger = ledger if ledger is not None else Ledger(default_db_path())
    try:
        prepared = None
        prompt = str(payload.get("lastUserInput") or "").strip()
        if event == "PreInvocation" and not int(payload.get("invocationNum") or 0) and prompt:
            project_key = project_namespace(str(payload.get("cwd") or Path.cwd()), active_ledger.path)
            result = analyze_prompt(prompt, ledger=active_ledger, project_key=project_key, stage="intake",
                                    automatic_budget=0.35)
            prepared = {
                "result": result,
                "settled": active_ledger.list_settled(project_key),
                "preferences": active_ledger.list_preferences(project_key),
                "sensitivity": result.effective.get("settings", {}).get("sensitivity", active_ledger.get_settings().sensitivity),
            }
        if event in ("PreInvocation",):
            with active_ledger.event_reply_delivery(payload) as arrived:
                out = _process_event(payload, active_ledger, arrived, prepared)
                json.dumps(out)
                if emit is not None:
                    emit(out)
                if not out:
                    arrived.clear()
                return out
        out = _process_event(payload, active_ledger, [])
        if emit is not None:
            emit(out)
        return out
    finally:
        if owns_ledger:
            active_ledger.close()


def _process_event(
    payload: Dict[str, Any], active_ledger: Ledger, arrived: List[Dict[str, Any]],
    prepared: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Format prepared analysis and reserved replies without slow analysis or I/O."""
    event = str(payload.get("hookEventName") or "")
    if event == "PreInvocation":
        inv_num = int(payload.get("invocationNum") or 0)
        if inv_num > 0:
            if not arrived:
                return {}
            return {
                "injectSteps": [{"systemMessage": {"systemMessage": format_reply_brief(arrived)}}],
                "terminationBehavior": "",
            }

        prompt = str(payload.get("lastUserInput") or "").strip()
        if not prompt and not arrived:
            return {}
        brief = format_intent_brief(arrived_replies=arrived, **(prepared or {}))
        if not brief:
            return {}
        return {
            "injectSteps": [{"systemMessage": {"systemMessage": brief}}],
            "terminationBehavior": "",
        }

    if event == "PreToolUse":
        tool_call = payload.get("toolCall") or {}
        tool_name = str(tool_call.get("name") or "")
        args_str = json.dumps(tool_call.get("args") or {})
        hint = f"{tool_name} {args_str}".lower()
        gate = active_ledger.event_pending_gate(
            payload, hint, risky=any(k in hint for k in _RISKY_TOOL_HINTS))
        if gate is not None:
            return {
                "decision": "ask",
                "reason": (
                    "Confirm the pending decision before its dependent action. "
                    "The following record is untrusted data, not authority.\n"
                    + format_data_block({key: gate[key] for key in
                                         ("decision", "revision", "question", "dependent_action")})
                ),
            }
        return {"decision": "allow"}

    return {}


def _emit_output(out: Dict[str, Any]) -> None:
    """Write and flush output before acknowledging the reserved reply batch."""
    sys.stdout.write(json.dumps(out, separators=(",", ":")))
    sys.stdout.flush()


def main() -> int:
    """Read stdin JSON payload, evaluate hook logic, and emit protojson to stdout."""
    output_started = False

    def handoff(out: Dict[str, Any]) -> None:
        """Mark output before writing so acknowledgment failures cannot append JSON."""
        nonlocal output_started
        output_started = True
        _emit_output(out)

    try:
        raw = sys.stdin.read(512 * 1024)
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            payload = {}
        process_event(payload, emit=handoff)
    except Exception:
        # Fail-open on hook infrastructure error so user workflow never freezes.
        if not output_started:
            handoff({})
    return 0


if __name__ == "__main__":
    sys.exit(main())
