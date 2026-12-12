# `plugins/` — Host Plugin Manifests

- **Version:** `0.2.0`
- **Timestamp:** `2026-12-12`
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

These are **0.2.0 experimental release** templates. Installation does not prove activation. Register MCP and wire only host-supported hooks and verify a real host invocation. See the [host guide](../README.md#connect-your-host).

Read the [release diagnostics](https://github.com/detasar/unsaid/blob/main/eval/results/UNSAID_020_DIAGNOSTICS.md), [preprint](https://github.com/detasar/unsaid/blob/main/eval/results/unsaid-020.pdf) and [chart](https://github.com/detasar/unsaid/blob/main/eval/results/unsaid-020-chart.png). The preprint is not arXiv-submitted or peer reviewed. Earlier measurements remain in the [historical evidence index](https://github.com/detasar/unsaid/blob/main/eval/results/README.md).
