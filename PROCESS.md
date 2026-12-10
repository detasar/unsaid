# Unsaid Process Graph

- **Version:** `0.1.0`
- **Last Updated:** `2026-12-10`

```mermaid
flowchart LR
    M0["Archive IntentSift\nv0.2.0-exp-archive"] --> M1["M1: Clean-Slate Unsaid Core\n(VoI, Ledger + MEMORY.md, Tier 0/1,\nHooks, Skill, 60-Case Eval)"]
    M1 --> M2["M2: Live Gemini & M5 Ollama\nBenchmarks (Flash, Pro v1,\ngpt-oss:20b 36-Task Critic)"]
    M2 --> M3["M3: Phase 1 v2 Calibration\n(Non-Poisoning Brief, Puzzle Guard,\nPro v2 16 + Repair/Memory 6)"]
    M3 --> M4["Faz 2: Install CLI, AGENTS.md,\nRepair Skill Polish & UX Pilot"]
    M4 --> M5["Faz 3: Public Unsaid GitHub Release"]
```

## Milestone Status

| Phase | Goal | Status | Evidence |
| :--- | :--- | :--- | :--- |
| **M0** | Preserve prior IntentSift experiments safely | Done | Tag `v0.2.0-exp-archive` (`c491754`), `main` (`e7b4818`) |
| **M1** | Build zero-dependency Unsaid core, `.unsaid/MEMORY.md` sync, hooks, lean skill, 60-case suite & offline tests | Done | `tests/` (19/19) + `eval/cases.json` (`0.0%` clear FP) |
| **M2** | Benchmark Gemini (`flash_lite`, `pro` v1) + Apple M5 Ollama (`gpt-oss:20b`) on 36 academic + subtle tasks | Done | `eval/results/GEMINI_FLASH_V1_REPORT.md`, `eval/results/LOCAL_CRITIC_ACADEMIC_REPORT.md` |
| **M3** | Phase 1 v2 holistic fixes + `Gemini Pro` `pro16` v2 re-check + Repair/`MEMORY.md`/False-Premise verification | Done | `eval/results/GEMINI_PRO_V1_VS_V2_REPORT.md`, `eval/results/REPAIR_MEMORY_REPORT.md` |
| **Faz 2** | Refine Turn 2 clean-repair rule in `SKILL.md`, build `unsaid install` + `AGENTS.md` + ZIP bundles, run Live Human UX Pilot | Next | — |
| **Faz 3** | Public GitHub repository & downloadable skill/plugin release | Pending | — |
