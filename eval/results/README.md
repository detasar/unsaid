# `eval/results/` — Live & Local Evaluation Artifacts

- **Version:** `0.1.0`
- **Timestamp:** `2026-12-10`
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
| `gemini_flash_36.json` | Raw transcripts and blind judge scores for `flash_lite` (`36` attempts, `21` ok, `15` HTTP 429). |
| `gemini_pro_16.json` | Raw transcripts and blind judge scores for `Gemini Pro` `pro16` v1 (`16/16` ok). |
| `gemini_pro_v2_16.json` | Raw transcripts and blind judge scores for `Gemini Pro` `pro16` v2 (`16/16` ok). |
| `gemini_pro_repair_memory.json` | Raw transcripts and blind judge scores for `Gemini Pro` Repair/Memory/False-Premise v1 verification (`6/6` ok). |
| `gemini_pro_repair_memory_v2.json` | Raw transcripts and blind judge scores for `Gemini Pro` Repair/Memory/False-Premise v2 verification (`6/6` ok). |
| `local_critic_academic_36.json` | Raw per-task 4-axis JSON critic predictions and latencies on Apple M5 Ollama (`gpt-oss:20b`). |
