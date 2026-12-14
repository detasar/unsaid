# Lifecycle hooks

[Connect a host](../docs/integrations.md) · [Scope and fallback](../docs/reference.md#hook-scope) · [Tests](../tests/test_hooks_and_mcp.py)

Both scripts accept host JSON on stdin and return advice on stdout. Keep the host’s normal approval checks.

| Adapter | Events handled |
| --- | --- |
| [Universal](universal_hook.py) | `UserPromptSubmit`, `PostToolUse`, `PreToolUse` |
| [Antigravity](antigravity_hook.py) | `PreInvocation` and `PreToolUse` |

## Isolate independent work

Suppose publishing the edition is waiting on a recipient. This universal event identifies an independent summary step.

```json
{
  "hookEventName": "PreToolUse",
  "job": "edition",
  "decision": "summary",
  "tool_name": "write_file",
  "tool_input": {}
}
```

For Antigravity, supply `"toolCall": {"name":"write_file","args":{}}` in place of `tool_name` and `tool_input`. Only trusted top-level tags can scope jobs. The same recipient decision stays on hold even if the tool name changes. A job alone conservatively gates risky calls within that job.

Reply events deliver up to four matching replies at a time. Empty, invalid or conflicting tags expose no stored question text and consume no replies. Use separate ledgers if your host cannot reliably tag concurrent jobs.
