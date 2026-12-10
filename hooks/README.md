# `hooks/` — Cross-Host Lifecycle Hooks

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `antigravity_hook.py` | Antigravity camelCase `PreInvocation` (`invocationNum==0` prompt analysis + `invocationNum>0` once-only async reply injection) and `PreToolUse` safety gate. |
| `universal_hook.py` | Codex CLI & Claude Code `UserPromptSubmit`, `PostToolUse`, and `PreToolUse` handler that reads real `stdin` prompt text and injects concise dynamic briefs only when needed. |
