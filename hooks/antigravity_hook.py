"""Google Antigravity lifecycle hook for Unsaid (PreInvocation & PreToolUse)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

# Ensure sibling `unsaid` package is importable regardless of cwd.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from unsaid.brief import format_intent_brief  # noqa: E402
from unsaid.detector import analyze_prompt  # noqa: E402
from unsaid.ledger import Ledger, default_db_path  # noqa: E402

_RISKY_TOOL_HINTS = ("run_command", "write_file", "edit_file", "bash", "shell", "delete", "deploy")


def process_event(payload: Dict[str, Any], ledger: Optional[Ledger] = None) -> Dict[str, Any]:
    """Process one Antigravity camelCase hook payload and return strict protojson response."""
    event = str(payload.get("hookEventName") or "")
    owns_ledger = ledger is None
    active_ledger = ledger if ledger is not None else Ledger(default_db_path())
    try:
        if event == "PreInvocation":
            inv_num = int(payload.get("invocationNum") or 0)
            arrived = active_ledger.pop_undelivered_replies()
            if inv_num > 0:
                if not arrived:
                    return {}
                lines = ["[Unsaid Async Reply Arrived]"] + [
                    f"- Decision `{r['decision']}` (job `{r['job']}`, rev {r['revision']}): "
                    f"user chose `{r['reply']}`. Apply immediately."
                    for r in arrived[:4]
                ]
                return {
                    "injectSteps": [{"systemMessage": {"systemMessage": "\n".join(lines)}}],
                    "terminationBehavior": "",
                }

            prompt = str(payload.get("lastUserInput") or "").strip()
            if not prompt and not arrived:
                return {}
            project_key = Path(str(payload.get("cwd") or "default")).name or "default"
            result = analyze_prompt(prompt, ledger=active_ledger, project_key=project_key)
            brief = format_intent_brief(
                result,
                settled=active_ledger.list_settled(project_key),
                preferences=active_ledger.list_preferences(project_key),
                arrived_replies=arrived,
                sensitivity=active_ledger.get_settings().sensitivity,
            )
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
            gate = active_ledger.has_pending_gate(action_hint=hint)
            if gate is not None and any(k in hint for k in _RISKY_TOOL_HINTS):
                return {
                    "decision": "ask",
                    "reason": (
                        f"Unsaid pending gate ({gate['decision']} rev {gate['revision']}): "
                        f"{gate['question']}"
                    ),
                }
            return {"decision": "allow"}

        return {}
    finally:
        if owns_ledger:
            active_ledger.close()


def main() -> int:
    """Read stdin JSON payload, evaluate hook logic, and emit protojson to stdout."""
    try:
        raw = sys.stdin.read(512 * 1024)
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            payload = {}
        out = process_event(payload)
    except Exception:
        # Fail-open on hook infrastructure error so user workflow never freezes.
        out = {}
    sys.stdout.write(json.dumps(out, separators=(",", ":")))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    from typing import Optional  # noqa: F401
    sys.exit(main())
