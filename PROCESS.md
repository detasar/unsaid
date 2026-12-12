# Unsaid development and release process

Version: 0.2.0 experimental candidate
Last updated: 2026-12-12

1. Define a focused change and preserve existing work, historical data and release bytes.
2. Implement the smallest complete change. Keep the measured skill and AGENTS.md frozen for this release.
3. Run offline acceptance checks on Python 3.9, 3.11 and 3.13. Record actual exit codes and investigate failures.
4. Have an independent reviewer check the same source candidate and test evidence. Correct findings before release.
5. Build all three deterministic ZIPs and SHA256SUMS.txt in `dist/v0.2.0/` from the reviewed source. Verify exact checksums before distributing the archives. Use a temporary output directory while developing.
6. Keep the release diagnostics, frozen observations and companion preprint together. AI-simulated interactions are not human-trial evidence.

Python 3.9+ with the standard library is supported. Profile schema stays at version 1. Saved profiles apply until changed. Hook events and MCP registration depend on the host. Files on disk do not prove activation. Runtime paths reference the retained unzipped plugin directory. Policy-only installations rely on the host following the rules. IntentSift is the deprecated predecessor. Legacy downloads remain unchanged.

## Scoped handoff candidate

This follow-up keeps version 0.2.0, profile schema 1, the measured skill, integration rules and historical assets unchanged. It connects the existing local detector to optional host observations, preserves required decisions and isolates tagged hook work and reply delivery. Revision replay compares the complete normalized choice/action contract; MCP notification depends on transaction-local insertion status.

Targeted offline regression checks support implementation debugging. Full multi-version acceptance and an independent review of the exact candidate remain connector/coordinator responsibilities. No new benchmark or automatic semantic-checking claim follows from these changes; release archives have not been rebuilt by this task.

Correction 1 addresses wildcard coverage of independent coordinated actions, explicit invalid MCP poll routing, and contextual question ordering. Regional and spanning action recognition use the same grammar over bounded passes. Host ordering changes presentation only: local gates remain first, all local decisions retain their triage, and host dependencies retain input order within tiers. No-host and invalid-batch ordering stays unchanged.

## Historical Unsaid 0.1.0-era process (retained)

The measurements below predate 0.2.0 and are not release acceptance evidence.

# Unsaid Process Graph

- **Version:** `0.1.0`
- **Last Updated:** `2026-12-11`

```mermaid
flowchart LR
    M0["Archive IntentSift\nv0.2.0-exp-archive"] --> M1["M1: Clean-Slate Unsaid Core\n(VoI, Ledger + MEMORY.md, Tier 0/1,\nHooks, Skill, 60-Case Eval)"]
    M1 --> M2["M2: Live Gemini & M5 Ollama\nBenchmarks (Flash, Pro v1,\ngpt-oss:20b 36-Task Critic)"]
    M2 --> M3["M3: Phase 1 v2 Calibration\n(Non-Poisoning Brief, Puzzle Guard,\nPro v2 16 + Repair/Memory 6)"]
    M3 --> M4A["Faz 2A: Silent Repair v2, Cross-Host\nInstaller, Deterministic dist/ & Pilot Kit"]
    M4A --> M4B["Faz 2B: Simulated UX Pilot\n& 50/50 Literature Proof (p=0.0215)"]
    M4B --> M5["Faz 3: Public Release on GitHub\n(detasar/unsaid v0.1.0 + CI)"]
```

## Milestone Status

| Phase | Goal | Status | Evidence |
| :--- | :--- | :--- | :--- |
| **M0** | Preserve prior IntentSift experiments safely | Done | Tag `v0.2.0-exp-archive` (`c491754`), `main` (`e7b4818`) |
| **M1** | Build zero-dependency Unsaid core, `.unsaid/MEMORY.md` sync, hooks, lean skill, 60-case suite & offline tests | Done | `tests/` (19/19) + `eval/cases.json` (`0.0%` clear FP) |
| **M2** | Benchmark Gemini (`flash_lite`, `pro` v1) + Apple M5 Ollama (`gpt-oss:20b`) on 36 academic + subtle tasks | Done | `eval/results/GEMINI_FLASH_V1_REPORT.md`, `eval/results/LOCAL_CRITIC_ACADEMIC_REPORT.md` |
| **M3** | Phase 1 v2 holistic fixes + `Gemini Pro` `pro16` v2 re-check + Repair/`MEMORY.md`/False-Premise verification | Done | `eval/results/GEMINI_PRO_V1_VS_V2_REPORT.md`, `eval/results/REPAIR_MEMORY_REPORT.md` |
| **Faz 2A** | Refine Turn 2 silent-repair rule in `SKILL.md` (`REPAIR_MEMORY_V2_REPORT.md`), build `unsaid install` + `integrations/` + deterministic `dist/` ZIPs + `pilot/` UX kit (`26/26` tests) | Done | `eval/results/REPAIR_MEMORY_V2_REPORT.md`, `dist/SHA256SUMS.txt`, `tests/` |
| **Faz 2B (Simulated)** | Run 12-task **Simulated Human UX Pilot** (Baseline vs Unsaid Full Plugin on `Gemini Pro` + `gpt-oss:20b` hook) | Done (AI Simulation) | `pilot/SIMULATED_UX_PILOT_REPORT.md` (`10/12` Hit `83.3%`, `0/12` Annoying, `4.58/5` usability; Baseline `5/12` Hit, `4/12` Annoying, `3.08/5`) |
| **Faz 2C (50-Task Science)** | Fix `SKILL.md` semantic-fork collapse + `12.0s` Tier 1 timeout (`0/50` timeouts) and verify **`50/50`** held-out tasks across 5 peer-reviewed benchmarks | Done | `eval/results/LITERATURE_50_V2_REPORT.md` (Plugin `36/50` `72.0%` vs Baseline `28/50` `56.0%`, `Update/WrongFlip = 9/1`, McNemar `p = 0.0215`; `29/29` unit tests) |
| **Faz 3** | Publish `https://github.com/detasar/unsaid` (`main` + tag `v0.1.0`), track `dist/` archives, and add GitHub Actions CI (`workflows/ci.yml`) | Done | `https://github.com/detasar/unsaid`, `dist/SHA256SUMS.txt`, `.github/workflows/ci.yml` |
