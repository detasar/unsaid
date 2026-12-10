# Unsaid Process Graph

- **Version:** `0.1.0`
- **Last Updated:** `2026-12-10`

```mermaid
flowchart LR
    M0["Archive IntentSift\nv0.2.0-exp-archive"] --> M1["Phase 1: Clean-Slate Unsaid Core\n(VoI, Ledger, Tier 0/1 Detector,\nHooks, Skill, 60-Case Eval)"]
    M1 --> M2["Phase 2: Live Gemini &\nOn-Prem Ollama Benchmarks\n(Baseline vs Skill vs Plugin)"]
    M2 --> M3["Phase 3: Empirical Iteration\n(Tune VoI & Critic Prompts)"]
    M3 --> M4["Phase 4: Live Human UX Pilot\n(10-15 Real Tasks + GitHub Release)"]
```

## Milestone Status

| Phase | Goal | Status | Evidence |
| :--- | :--- | :--- | :--- |
| **M0** | Preserve prior IntentSift experiments safely | Done | Tag `v0.2.0-exp-archive` (`c491754`), `main` (`e7b4818`) |
| **M1** | Build zero-dependency Unsaid core, hooks, lean skill, 60-case suite & offline tests | In Progress | `tests/` + `eval/cases.json` |
| **M2** | Benchmark Gemini + on-prem Ollama (`qwen3:8b`, `gemma4:12b`, `qwen3.5:9b`) | Pending | — |
| **M3** | Refine weak spots surfaced by live benchmarks | Pending | — |
| **M4** | Live human UX pilot & public GitHub skill/plugin release | Pending | — |
