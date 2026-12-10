# `eval/` — Bilingual Benchmark & Rubric

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `cases.json` | 60 bilingual cases (30 Turkish + 30 English): 20 `clear`, 20 `ambiguous`, 10 `repair`, 10 `async_split`. |
| `rubric.py` | Objective scoring for Clear False-Positive Rate, Ambiguous/Repair/Irreversible Recall, Strict Sensitivity Monotonicity, and strict output formatting. |
| `runner_ollama.py` | CLI runner evaluating Tier 0 vs Tier 0+Ollama detector and paired Baseline vs Unsaid comparisons on local Ollama models. |
