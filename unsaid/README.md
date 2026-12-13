# `unsaid/` — Core Engine

- **Version:** `0.5.0`
- **Timestamp:** `2026-12-13`
- **Branch:** `unsaid` (clean-slate architecture)
- **Rollback** · Use the previous published Unsaid 0.2.0 package with its matching instructions.

## Contents Index

| File | Purpose |
| :--- | :--- |
| `__init__.py` | Package version (`0.5.0`) and public API exports. |
| `__main__.py` | Module entry point (`python3 -m unsaid ...`). |
| `preferences.py` | Version-1 saved phase profiles and validated human onboarding choices. |
| `models.py` | Frozen dataclasses and strict schema validation for settings, uncertainties, VoI decisions, repair signals, and analysis results. |
| `voi.py` | Value-of-Information (VoI) scoring, resolution strategy matching, and sensitivity-calibrated triage (`resolve_quietly`, `assume_with_receipt`, `ask_focused`, `gate_action`). |
| `ledger.py` | Privacy-hardened SQLite store (`0o700`/`0o600`, `O_NOFOLLOW`) for settings, settled decisions, active assumptions, learned preferences, async questions, and UX feedback. |
| `detector.py` | Two-tier independent ambiguity & repair detector: deterministic <15 ms Tier 0 (TR/EN) + pluggable counterfactual Tier 1 critic (Ollama / OpenAI-compatible) with fail-open timeout safety. |
| `brief.py` | Concise 0-byte-when-clear dynamic brief formatter for hooks and active async reply injection. |
| `channels.py` | Zero-freeze async reply channels: macOS desktop notification + interactive CLI watch (`LocalWatchChannel`) and 1-tap Inline Keyboard `TelegramChannel`. |
| `route.py` | Strict model-neutral observation routing using saved phase policy and read-only pending scope; no detector, writes or authority. |
| `mcp_server.py` | Bounded newline-delimited JSON-RPC 2.0 MCP stdio server (`unsaid_route`, `unsaid_analyze`, `unsaid_ask_async`, `unsaid_poll_replies`, `unsaid_ledger`). |
| `installer.py` | Cross-host installer, uninstaller, and status checker for `antigravity`, `codex`, `claude`, `agents-md`, and `ollama` with symlink refusal. |
| `pilot.py` | Live Human UX Pilot logger (`0o600`, `O_NOFOLLOW`) and Go/No-Go readiness report generator. |
| `cli.py` | Human CLI (`setup`, `analyze`, `watch`, `reply`, `pending`, `ledger`, `telegram`, `feedback`, `install`, `uninstall`, `status`, `pilot`, `mcp`). |

## Diagnostic decision handoff (preserved)

`detector.py` shares actual risk-grammar matches between coordination and modifier scopes. `mcp_server.py` accepts at most three optional contextual `host_gaps`, validates whole batches and triages additions using the resolved stage policy while preserving required local decisions. See the root README for the input and host responsibilities; observations never grant authority.

`ledger.py` shares explicit host-scope validation across both hooks and reply consumers. Reusing a job/decision/revision requires the same normalized question, ordered options, recommendation, dependent action and gate flag. Changed contracts or superseded revisions require a new revision. Transaction-local insertion status lets MCP notify only a new pending question; identical replay has no notification side effect.

The experimental route accepts stage, job in full mode only, basis, then ordered observations. Compare finished outputs for the same brief before reporting a live gap. Keep drafts and reasoning private. See the root README for executable examples in both MCP modes.
