# `unsaid/` — Core Engine

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
- **Branch:** `unsaid` (clean-slate architecture)
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main` (for published `IntentSift v0.1.0`)

## Contents Index

| File | Purpose |
| :--- | :--- |
| `__init__.py` | Package version (`0.1.0`) and public API exports. |
| `__main__.py` | Module entry point (`python3 -m unsaid ...`). |
| `models.py` | Frozen dataclasses and strict schema validation for settings, uncertainties, VoI decisions, repair signals, and analysis results. |
| `voi.py` | Value-of-Information (VoI) scoring, resolution strategy matching, and sensitivity-calibrated triage (`resolve_quietly`, `assume_with_receipt`, `ask_focused`, `gate_action`). |
| `ledger.py` | Privacy-hardened SQLite store (`0o700`/`0o600`, `O_NOFOLLOW`) for settings, settled decisions, active assumptions, learned preferences, async questions, and UX feedback. |
| `detector.py` | Two-tier independent ambiguity & repair detector: deterministic <15 ms Tier 0 (TR/EN) + pluggable counterfactual Tier 1 critic (Ollama / OpenAI-compatible) with fail-open timeout safety. |
| `brief.py` | Concise 0-byte-when-clear dynamic brief formatter for hooks and active async reply injection. |
| `channels.py` | Zero-freeze async reply channels: macOS desktop notification + interactive CLI watch (`LocalWatchChannel`) and 1-tap Inline Keyboard `TelegramChannel`. |
| `mcp_server.py` | Bounded newline-delimited JSON-RPC 2.0 MCP stdio server (`unsaid_analyze`, `unsaid_ask_async`, `unsaid_poll_replies`, `unsaid_ledger`). |
| `installer.py` | Cross-host installer, uninstaller, and status checker for `antigravity`, `codex`, `claude`, `agents-md`, and `ollama` with symlink refusal. |
| `pilot.py` | Live Human UX Pilot logger (`0o600`, `O_NOFOLLOW`) and Go/No-Go readiness report generator. |
| `cli.py` | Human CLI (`setup`, `analyze`, `watch`, `reply`, `pending`, `ledger`, `telegram`, `feedback`, `install`, `uninstall`, `status`, `pilot`, `mcp`). |
