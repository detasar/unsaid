# `plugins/` — Host Plugin Manifests

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| Folder / File | Target Host | Purpose |
| :--- | :--- | :--- |
| `antigravity/plugin.json` | Google Antigravity | Native plugin manifest (`unsaid`). |
| `antigravity/hooks.json` | Google Antigravity | `PreInvocation` + `PreToolUse` lifecycle hook wiring. |
| `antigravity/mcp_config.json` | Google Antigravity | Stdio MCP server configuration (`python3 -B -m unsaid mcp`). |
| `universal/plugin.json` | OpenAI Codex CLI / Claude Code | Portable plugin manifest (`unsaid`). |
| `universal/hooks.json` | OpenAI Codex CLI / Claude Code | `UserPromptSubmit`, `PostToolUse`, `PreToolUse` lifecycle hooks. |
| `universal/mcp.json` | OpenAI Codex CLI / Claude Code | Stdio MCP server configuration. |
