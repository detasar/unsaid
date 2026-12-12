# `scripts/` — Build & Release Automation

- **Version:** `0.2.0`
- **Timestamp:** `2026-12-12`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `__init__.py` | Marks `scripts` as an importable Python package for tests and automation. |
| `build_dist.py` | Deterministic builder generating `dist/v0.2.0/unsaid-skill.zip`, `dist/v0.2.0/unsaid-plugin.zip`, `dist/v0.2.0/unsaid-agents-md.zip`, and `dist/v0.2.0/SHA256SUMS.txt`. |
