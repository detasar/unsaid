# `eval/results/` — Live & Local Evaluation Artifacts

- **Version:** `0.2.0`
- **Timestamp:** `2026-12-12`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `GEMINI_FLASH_V1_REPORT.md` | Live 36-task Gemini `flash_lite` 3-arm report (`21/36` completed before HTTP 429 quota limit). |
| `GEMINI_BENCHMARK_REPORT.md` | Combined Gemini (`flash_lite` + `pro` v1 `pro16`) scorecard and per-source breakdown. |
| `GEMINI_PRO_V1_VS_V2_REPORT.md` | Side-by-side `Gemini Pro` `pro16` comparison before (`v1`) and after (`v2`) Phase 1 holistic fixes (`16/16` completed, `0` errors). |
| `LOCAL_CRITIC_ACADEMIC_REPORT.md` | Apple M5 Ollama 36-task 4-Axis Second-Eye Critic calibration (`gpt-oss:20b` vs `gemma4:12b` vs `qwen3.5:9b`). |
| `REPAIR_MEMORY_REPORT.md` | Live `Gemini Pro` 6-task verification (v1 SKILL) of Turn 2 repair, Turn 3 fresh-session `.unsaid/MEMORY.md` retention, and false-premise checks. |
| `REPAIR_MEMORY_V2_REPORT.md` | Live `Gemini Pro` 6-task re-verification (v2 silent-repair SKILL) showing Turn 2 clean repair `2/3`, Turn 3 retention `3/3`, and false-premise `3/3`. |
| `LITERATURE_50_REPORT.md` | Held-out 50-task v1 partial run (`24/50` before HTTP 429 quota) identifying the `4.5s` hook timeout (`27/50`) and semantic-fork coding collapses. |
| `LITERATURE_50_V2_REPORT.md` | Full **`50/50`** held-out peer-reviewed report (`v2`: `12.0s` Tier 1 timeout, semantic-fork SKILL rule) — Plugin `36/50 (72.0%)` vs Baseline `28/50 (56.0%)`, McNemar `p = 0.0215`. |
| `gemini_flash_36.json` | Raw transcripts and blind judge scores for `flash_lite` (`36` attempts, `21` ok, `15` HTTP 429). |
| `gemini_pro_16.json` | Raw transcripts and blind judge scores for `Gemini Pro` `pro16` v1 (`16/16` ok). |
| `gemini_pro_v2_16.json` | Raw transcripts and blind judge scores for `Gemini Pro` `pro16` v2 (`16/16` ok). |
| `gemini_pro_repair_memory.json` | Raw transcripts and blind judge scores for `Gemini Pro` Repair/Memory/False-Premise v1 verification (`6/6` ok). |
| `gemini_pro_repair_memory_v2.json` | Raw transcripts and blind judge scores for `Gemini Pro` Repair/Memory/False-Premise v2 verification (`6/6` ok). |
| `lit50_hook_cache.json` | Cached v1 (`4.5s` timeout) Apple M5 `gpt-oss:20b` hook outputs for the 50 held-out tasks. |
| `lit50_hook_cache_v2.json` | Cached v2 (`12.0s` timeout, `0/50` timeouts, `20/50` non-zero signals) Apple M5 `gpt-oss:20b` hook outputs. |
| `gemini_pro_lit50.json` | Raw v1 50-task JSON checkpoint (`24/50` ok before HTTP 429). |
| `gemini_pro_lit50_v2.json` | Full v2 **`50/50` ok** raw transcripts and blind 3-way judge scores across all 5 benchmarks. |
| `local_critic_academic_36.json` | Raw per-task 4-axis JSON critic predictions and latencies on Apple M5 Ollama (`gpt-oss:20b`). |

## 0.2.0 experimental release

Read the diagnostics alongside the frozen cases, observations and protocol. The companion note is a preprint and is not arXiv-submitted or peer reviewed. Historical figures above belong to Unsaid 0.1.0-era experiments.

| File | Purpose |
| --- | --- |
| [UNSAID_020_DIAGNOSTICS.md](UNSAID_020_DIAGNOSTICS.md) | Release diagnostics |
| [unsaid-020-cases.json](unsaid-020-cases.json) | Release cases |
| [unsaid-020-confirmation.json](unsaid-020-confirmation.json) | Confirmation observations |
| [unsaid-020-observations.json](unsaid-020-observations.json) | Experimental observations |
| [unsaid-020.pdf](unsaid-020.pdf) | Companion preprint, not arXiv-submitted |
| [unsaid-020.tex](unsaid-020.tex) | Preprint LaTeX source |
| [unsaid-020-chart.png](unsaid-020-chart.png) | Companion chart |
| [unsaid-020-protocol.md](unsaid-020-protocol.md) | Frozen protocol |
