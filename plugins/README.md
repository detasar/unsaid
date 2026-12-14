# Host templates

[Setup and activation checks](../docs/integrations.md#host-templates) · [Hook scope](../docs/reference.md#hook-scope)

| Host | Manifest | Optional events | Tool server |
| --- | --- | --- | --- |
| Antigravity | [plugin.json](antigravity/plugin.json) | [hooks.json](antigravity/hooks.json) | [mcp_config.json](antigravity/mcp_config.json) |
| Claude Code and Codex CLI | [plugin.json](universal/plugin.json) | [hooks.json](universal/hooks.json) | [mcp.json](universal/mcp.json) |

These templates illustrate the intended wiring. The [installer](../unsaid/installer.py) generates commands for the retained plugin directory and a separate TOML snippet for Codex. Inspect the actual paths, register supported events and verify a real invocation. File presence alone tells you nothing about host activation.
