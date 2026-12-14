# Offline tests

Run from the repository root. The tests use the Python standard library, synthetic data, isolated temporary storage and mocked services.

```sh
python3 -B -m unittest discover -s tests
```

| What might break? | Where to look |
| --- | --- |
| Detecting an action, grouping related operations or preserving exact operands | [Detector](test_detector.py), [overlap](test_regions.py), [release contract](test_release_contract.py) |
| Thresholds, ownership, evidence and saved stage settings | [Triage](test_voi.py), [preferences](test_phase_preferences.py) |
| Ledger permissions, revisions and reply isolation | [Ledger](test_ledger.py), [invariants](test_review_invariants.py) |
| Hook events, empty responses on clear requests and MCP observations | [Hooks and MCP](test_hooks_and_mcp.py) |
| Local watchers, simulated Telegram delivery and sender checks | [Channels](test_channels.py) |
| Installation, Unicode paths, dry runs and removal | [Installer](test_installer.py) |
| ZIP reproducibility, symlink refusal and pilot logging | [Packaging](test_packaging_and_pilot.py), [release contract](test_release_contract.py) |

A clean test run verifies the local code paths. Check actual host activation and the delivered work separately.

[Contribution checks](../CONTRIBUTING.md#verify-your-change) · [CI workflow](../.github/workflows/ci.yml) · [Study results](../research/README.md)
