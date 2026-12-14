# `hooks/` — Cross-Host Lifecycle Hooks

- **Version:** `0.2.0`
- **Timestamp:** `2026-12-12`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `antigravity_hook.py` | Antigravity camelCase `PreInvocation` (`invocationNum==0` prompt analysis + `invocationNum>0` once-only async reply injection) and `PreToolUse` safety gate. |
| `universal_hook.py` | Codex CLI & Claude Code `UserPromptSubmit`, `PostToolUse`, and `PreToolUse` handler that reads real `stdin` prompt text and injects concise dynamic briefs only when needed. |

## Explicit host scope

Both consumers accept top-level `job`, `job_key` or `jobKey`, and optional `decision` when a job is present. The integration supplies these IDs; they are never inferred from prompt text, tool arguments or quoted data. Aliases must agree and each ID must pass ledger ID validation. Missing IDs retain the conservative unscoped contract. Invalid, empty or conflicting IDs deliver no replies and return a generic scope question before a tool step, without stored question text.

Universal event example (use `toolCall: {"name":"write_file","args":{}}` instead of `tool_name`/`tool_input` for Antigravity):

```json
{
  "hookEventName": "PreToolUse",
  "job": "edition",
  "decision": "summary",
  "tool_name": "write_file",
  "tool_input": {}
}
```

While `edition/recipient` holds publication, this separately tagged summary step can continue. A different tagged job, such as `budget`, is also independent. A matching `edition/recipient` gate still applies with an unknown tool name or stale revision hint; a job alone conservatively gates risky calls within that job. Reply events use the same validated tags and only consume matching replies, in batches of at most four.

Hosts must check authority and retain their normal approval flow: plugin records are advisory, not consent. Use a separate ledger for each concurrent job if the integration cannot tag work.
