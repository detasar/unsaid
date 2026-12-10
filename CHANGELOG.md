# Changelog

## Unsaid `0.1.0` — 2026-12-10 (`unsaid` orphan branch)

Clean-slate architectural rebuild focused on decoupled detection, Value-of-Information triage, zero-freeze async channels, and zero-bloat prompts:

- **Core engine (`unsaid/`):** Added frozen dataclasses (`models.py`), Value-of-Information triage (`voi.py`), privacy-hardened SQLite Intent Ledger (`ledger.py`), two-tier TR/EN ambiguity & repair detector (`detector.py`), 0-byte-when-clear dynamic brief (`brief.py`), local macOS watch + 1-tap Telegram Inline Keyboard channels (`channels.py`), stdio MCP server (`mcp_server.py`), and human CLI (`cli.py`).
- **Lean skill (`skills/unsaid/SKILL.md`):** Condensed canonical skill below 30 lines, eliminating instruction bloat and format regressions.
- **Cross-host hooks (`hooks/`, `plugins/`):** Added Antigravity (`PreInvocation`, `PreToolUse`) and Codex/Claude (`UserPromptSubmit`, `PostToolUse`, `PreToolUse`) hooks that actually parse `stdin` prompts and inject arrived async replies into active turns.
- **Benchmark & tests (`eval/`, `tests/`):** Added 60 bilingual (30 TR + 30 EN) benchmark cases across `clear`, `ambiguous`, `repair`, and `async_split`, plus comprehensive offline unit tests.

### Historical Lineage (Preserved in Git)
- `v0.2.0-exp-archive` (`detection-first` @ `c491754`): Archived experimental IntentSift R2 / delivery-repair candidate and qualification studies.
- `v0.1.0` (`main` @ `e7b4818`): Published initial IntentSift release.
