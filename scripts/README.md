# `scripts/` — Build & Release Automation

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `__init__.py` | Marks `scripts` as an importable Python package for tests and automation. |
| `build_dist.py` | Deterministic builder generating `dist/unsaid-skill.zip`, `dist/unsaid-plugin.zip`, `dist/unsaid-agents-md.zip`, and `dist/SHA256SUMS.txt`. |
