# `plugins/` — Host Plugin Manifests

- **Version:** `0.4.0`
- **Timestamp:** `2026-12-13`
- **Branch:** `unsaid`
- **Rollback** · Use the previous published Unsaid 0.2.0 package with its matching instructions.

## Contents Index

| Folder / File | Target Host | Purpose |
| :--- | :--- | :--- |
| `antigravity/plugin.json` | Google Antigravity | Native plugin manifest (`unsaid`). |
| `antigravity/hooks.json` | Google Antigravity | `PreInvocation` + `PreToolUse` lifecycle hook wiring. |
| `antigravity/mcp_config.json` | Google Antigravity | Stdio MCP server configuration (`python3 -B -m unsaid mcp`). |
| `universal/plugin.json` | OpenAI Codex CLI / Claude Code | Portable plugin manifest (`unsaid`). |
| `universal/hooks.json` | OpenAI Codex CLI / Claude Code | `UserPromptSubmit`, `PostToolUse`, `PreToolUse` lifecycle hooks. |
| `universal/mcp.json` | OpenAI Codex CLI / Claude Code | Stdio MCP server configuration. |

These are **0.4.0 experimental candidate** templates. Installation does not prove activation. Use skill + MCP for contextual `unsaid_route`; activate diagnostic hook templates only if chosen and supported. Verify a real host invocation. See the [host guide](../README.md#connect-your-host).

Previous 0.2.0 evidence: [release diagnostics](https://github.com/detasar/unsaid/blob/main/eval/results/UNSAID_020_DIAGNOSTICS.md), [preprint](https://github.com/detasar/unsaid/blob/main/eval/results/unsaid-020.pdf) and [chart](https://github.com/detasar/unsaid/blob/main/eval/results/unsaid-020-chart.png). The preprint is not arXiv-submitted or peer reviewed. Earlier measurements remain in the [historical evidence index](https://github.com/detasar/unsaid/blob/main/eval/results/README.md).

The experimental route accepts stage, job in full mode only, basis, then ordered observations. Compare finished outputs for the same brief before reporting a live gap. Keep drafts and reasoning private. See the root README for executable examples in both MCP modes.
