# `integrations/` — Cross-Host Templates & Setup Guides

- **Version:** `0.5.0`
- **Timestamp:** `2026-12-13`
- **Branch:** `unsaid`
- **Rollback** · Use the previous published Unsaid 0.2.0 package with its matching instructions.

## Contents Index

| File | Purpose |
| :--- | :--- |
| `AGENTS.md` | Drop-in `AGENTS.md` rules block delimited by `<!-- UNSAID:START -->` and `<!-- UNSAID:END -->` for repository-wide agent instructions. |

## Host Setup

See the [current host guide](../README.md#connect-your-host) for Codex/ChatGPT,
Claude Code, Antigravity, Grok, Ollama and AGENTS.md. Installer outputs are
configuration templates. Verify registration and actual execution in your host.
Instructions-only installs do not run the ledger, detector or channels.

Use skill + MCP with `unsaid_route` as the primary contextual path. The host supplies observations; hooks cannot infer them. Diagnostic hook templates are optional.

The experimental route accepts stage, job in full mode only, basis, then ordered observations. Compare finished outputs for the same brief before reporting a live gap. Keep drafts and reasoning private. See the root README for executable examples in both MCP modes.
