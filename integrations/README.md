# `integrations/` — Cross-Host Templates & Setup Guides

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `AGENTS.md` | Drop-in `AGENTS.md` rules block delimited by `<!-- UNSAID:START -->` and `<!-- UNSAID:END -->` for repository-wide agent instructions. |

## Host Setup Summary

| Host | Quick Install Command / Target | Notes |
| :--- | :--- | :--- |
| **Google Antigravity** | `python3 -m unsaid install --host antigravity` | Installs skill, `rules/AGENTS.md`, `PreInvocation`/`PreToolUse` hooks, and stdio MCP config into `~/.gemini/config/plugins/unsaid`. |
| **Codex CLI / ChatGPT** | `python3 -m unsaid install --host codex` | Installs skill, `UserPromptSubmit`/`PostToolUse`/`PreToolUse` hooks, `mcp.json`, and `codex_mcp_snippet.toml` into `~/.codex` (or upload `dist/unsaid-skill.zip` in ChatGPT Skills). |
| **Claude Code** | `python3 -m unsaid install --host claude` | Installs skill, universal hooks, and `mcp.json` into `~/.claude`. |
| **AGENTS.md (Universal)** | `python3 -m unsaid install --host agents-md` | Idempotently inserts/updates the fenced Unsaid block inside `<target>/AGENTS.md` without modifying surrounding rules. |
| **Grok** | Copy `skills/unsaid/SKILL.md` or `integrations/AGENTS.md` | Paste directly into Custom Instructions or Project Instructions. |
| **Ollama (On-Prem)** | `python3 -m unsaid install --host ollama` | Writes `system_prompt.txt` and `Modelfile.unsaid` (`ollama create unsaid-qwen3 -f Modelfile.unsaid`). |
