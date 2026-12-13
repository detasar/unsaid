# `tests/` — Offline Unit & Integration Tests

- **Version:** `0.5.0`
- **Timestamp:** `2026-12-13`
- **Branch:** `unsaid`
- **Rollback** · Use the previous published Unsaid 0.2.0 package with its matching instructions.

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
| `test_release_contract.py` | Experimental release versions, packaged CLI/MCP action identity, all hook holds under memory clipping, exact operand scopes, symlink-safe builds, bounded repetition and blocked SIGALRM fallback. |
| `test_phase_preferences.py` | Saved phase profiles, explicit stage selection and CLI/MCP preference parity. |
| `test_review_invariants.py` | Scoped delivery, untrusted data framing and required holds across sensitivity settings. |

| `test_route.py` | Strict contextual routing, saved stage policy, upstream source checks, scoped pending holds, no writes/model calls, actual MCP and installed ZIP. |

## Handoff regression matrix

The detector tests cover recognized action categories on both sides of coordinated scope boundaries, single sends with multiple recipients, literal/path opacity, deduplication and modifier locality. MCP tests exercise advertised schema and real `tools/call` handling, all-or-nothing optional validation, collisions, local gate priority, stage profiles and mocked notification replay. Ledger tests compare the complete normalized choice/action contract and reject stale replay after delivery. Both hook formats exercise job aliases, exact decisions with unknown tools/stale revisions, independent work, malformed tags and reply isolation; existing 4+1+0 delivery checks remain.

These tests use isolated temporary ledgers and offline or mocked backends. Run offline acceptance separately from independent review and real host activation.

Correction regressions also compare complete coordinated dispatch identities in either order (including drafts and multiple recipients), reject explicit invalid poll jobs through real MCP responses with two isolated jobs, and preserve host dependency order under saved stage profiles while retaining local gates, high-impact obligations and human ownership.
