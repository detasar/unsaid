# `.github/` — Continuous Integration

- **Version:** `0.2.0`
- **Timestamp:** `2026-12-12`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `workflows/ci.yml` | Ubuntu 24.04 / setup-python v6 workflow verifying all offline unit tests on Python 3.9, 3.11, and 3.13, plus `dist/v0.2.0/SHA256SUMS.txt` reproducibility. |
| `PULL_REQUEST_TEMPLATE.md` | Pull Request checklist enforcing Unsaid Python 3.9+, 0-byte clear restraint, and benchmark evidence criteria. |
