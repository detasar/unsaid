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
| `fetch_academic_benchmark.py` | Fetches and deterministically samples 36 tasks from AskBench (MIT), ClarifyCodeBench (MIT labels), CLAMBER (ACL 2024), and hard TR/EN subtle traps. |
| `live_benchmark.json` | Frozen 36-task benchmark (`22` should_ask, `14` clear) with upstream IDs, licenses, and gold answers. |
| `gemini_live_workflow.py` | Live 3-arm blind interactive `run_workflow` harness comparing Baseline vs Unsaid Skill vs Unsaid Full Plugin on Gemini Flash and Pro. |
| `eval_critic_academic.py` | Evaluates Unsaid's 4-Axis Second-Eye Critic across all 36 academic + subtle tasks on local Apple M5 Ollama models. |
| `summarize_gemini_results.py` | Aggregates Gemini live results into per-source scorecards and qualitative win/failure diagnostics (`eval/results/GEMINI_BENCHMARK_REPORT.md`). |
| `repair_memory_cases.json` | 6 bilingual tasks (`RM_01..03` multi-turn repair + fresh-session `.unsaid/MEMORY.md` retention; `FP_01..03` false-premise / anti-sycophancy traps). |
| `repair_memory_workflow.py` | Live 2-arm (`baseline` vs `unsaid`) `run_workflow` harness for multi-turn repair, cross-session memory retention, and false-premise checks (`REPAIR_MEMORY_REPORT.md` / `REPAIR_MEMORY_V2_REPORT.md`). |
| `simulate_ux_pilot_workflow.py` | Paired Baseline vs Unsaid Full Plugin **Simulated Human UX Pilot** runner (`Gemini Pro` + M5 `gpt-oss:20b` hook) outputting `pilot/SIMULATED_UX_PILOT_REPORT.md`. |
| `fetch_literature_50.py` | Fetches and freezes a zero-leakage 50-task held-out suite across ClarifyCodeBench, CLAMBER, AskBench, FalseQA, and AmbigQA. |
| `literature_50.json` | Frozen 50-task held-out scientific benchmark (`10` per source; `32` `should_intervene=True`, `18` `direct`). |
| `literature_50_workflow.py` | Resumable 3-arm (`Baseline` vs `Skill` vs `Plugin`) interactive evaluator across `literature_50.json`. |
| `summarize_lit50.py` | Computes Wilson 95% CI, exact two-sided McNemar `p`, Recall, False-Friction, Precision/F1, and diagnostic root-cause breakdowns. |
| `results/` | Timestamped JSON transcripts and Markdown reports from live Gemini (`flash_lite`, `pro`) and local Ollama (`gpt-oss:20b`) runs. |
