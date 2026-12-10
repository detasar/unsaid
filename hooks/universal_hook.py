"""Universal lifecycle hook for Codex CLI and Claude Code (UserPromptSubmit, PreToolUse, PostToolUse)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from unsaid.brief import format_intent_brief  # noqa: E402
from unsaid.detector import analyze_prompt  # noqa: E402
from unsaid.ledger import Ledger, default_db_path  # noqa: E402

_RISKY_TOOL_HINTS = ("bash", "shell", "command", "write", "edit", "delete", "deploy")


def process_event(payload: Dict[str, Any], ledger: Optional[Ledger] = None) -> Dict[str, Any]:
    """Process one Codex/Claude stdin hook event and return hookSpecificOutput JSON."""
    event = str(payload.get("hookEventName") or payload.get("hook_event_name") or "UserPromptSubmit")
    owns_ledger = ledger is None
    active_ledger = ledger if ledger is not None else Ledger(default_db_path())
    try:
        if event == "UserPromptSubmit":
            prompt = str(payload.get("prompt") or payload.get("user_prompt") or "").strip()
            arrived = active_ledger.pop_undelivered_replies()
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
                "hookSpecificOutput": {
                    "hookEventName": "UserPromptSubmit",
                    "additionalContext": brief,
                }
            }

        if event == "PostToolUse":
            arrived = active_ledger.pop_undelivered_replies()
            if not arrived:
                return {}
            lines = ["[Unsaid Async Reply Arrived]"] + [
                f"- Decision `{r['decision']}` (job `{r['job']}`, rev {r['revision']}): "
                f"user chose `{r['reply']}`. Apply immediately."
                for r in arrived[:4]
            ]
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "additionalContext": "\n".join(lines),
                }
            }

        if event == "PreToolUse":
            tool_name = str(payload.get("tool_name") or payload.get("toolName") or "")
            tool_input = json.dumps(payload.get("tool_input") or payload.get("toolInput") or {})
            hint = f"{tool_name} {tool_input}".lower()
            gate = active_ledger.has_pending_gate(action_hint=hint)
            if gate is not None and any(k in hint for k in _RISKY_TOOL_HINTS):
                return {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "ask",
                        "permissionDecisionReason": (
                            f"Unsaid pending gate ({gate['decision']} rev {gate['revision']}): "
                            f"{gate['question']}"
                        ),
                    }
                }
            return {}

        return {}
    finally:
        if owns_ledger:
            active_ledger.close()


def main() -> int:
    """Read stdin JSON payload, evaluate hook logic, and emit JSON to stdout."""
    try:
        raw = sys.stdin.read(512 * 1024)
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            payload = {}
        out = process_event(payload)
    except Exception:
        out = {}
    sys.stdout.write(json.dumps(out, separators=(",", ":")))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
