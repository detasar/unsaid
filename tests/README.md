# `tests/` — Offline Unit & Integration Tests

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

Run the entire offline test suite from repository root:

```sh
python3 -m unittest discover -s tests -v
```

## Contents Index

| File | Coverage |
| :--- | :--- |
| `test_voi.py` | VoI scoring, ownership overrides, strategy resolution, irreversible gating, and strict sensitivity monotonicity. |
| `test_ledger.py` | `0o700`/`0o600` permissions, symlink refusal, settled decisions, assumptions, preferences, revision superseding, TTL expiry, once-only reply delivery, and UX feedback. |
| `test_detector.py` | Tier 0 TR/EN detection, ledger conflicts, mocked Tier 1 counterfactual critic & fail-open behavior, `eval/cases.json` integrity, and Tier 0 60-case benchmark verification. |
| `test_hooks_and_mcp.py` | Antigravity & universal hooks (`PreInvocation`, `UserPromptSubmit`, `PostToolUse`, `PreToolUse`), dynamic 0-byte clear restraint, and JSON-RPC MCP server tools. |
| `test_channels.py` | Telegram 1-tap Inline Keyboard (`callback_query`) & free-text matching, wrong-sender rejection, `LocalWatchChannel`, and CLI commands. |
| `test_installer.py` | Dry-run safety, all-host install/status/uninstall in paths with spaces & Turkish characters, `AGENTS.md` idempotency, and symlink refusal. |
| `test_packaging_and_pilot.py` | Deterministic `dist/` SHA-256 ZIP builds, unpacked portability smoke checks, and Live Human UX Pilot `0600` logging + Go/No-Go math. |
