# Unsaid development and release process

Version: 0.5.0 experimental candidate
Last updated: 2026-12-13

1. Bound the change. Preserve user edits, previous releases and all historical evidence.
2. Implement the contextual route and synchronized standalone policy. Keep diagnostic detector and hook contracts intact.
3. Run offline acceptance on Python 3.9, 3.11 and 3.13 and the existing Tier 0 rubric once, recording real exit codes. Keep model experiments separate from these offline checks.
4. Review the exact candidate and its test evidence before promotion.
5. After acceptance, build the three deterministic ZIPs and SHA256SUMS.txt in `dist/v0.5.0/` and verify checksums before distribution. Develop with temporary output directories. A local build carries no release approval.
6. Preserve previous 0.2.0 archives and evidence byte-for-byte. No historical score establishes this candidate's performance.

Python 3.9+ standard library. Profile schema remains version 1. Existing saved stage policy and preferred channel are authoritative. Skill + MCP is the primary host path. Lifecycle hooks are optional diagnostics. Installation templates do not prove activation, and channel preference does not prove delivery.

## Decision boundary in 0.5

Before deciding whether to interrupt, identify which choice the assistant would make for the owner. Look for evidence selecting one outcome or test whether both uses can accept the same artifact unchanged. If neither settles the decision, report the gap and the scope of rework. Apply the existing phase settings only after this step. Keep the observation protocol compact. The research record separates awareness, reported decisions, recommended questions, actual questions and verified deliveries.

## Native host integration

For personal sessions without named jobs, `--route-session` creates a private identifier per process and reuses the same read-only handler. It cannot resume a pending named job. For one durable task, the host launches `python3 -B -m unsaid mcp --route-job JOB_ID` with its own unique opaque ID and stops the server when the task ends. Validate the ID before opening the ledger. Expose and accept only read-only `unsaid_route(stage, basis, observations)`. Inject the binding into the existing validated dispatcher without changing observation policy, the standalone skill or AGENTS pin. Ordinary multi-job registration remains separate.

Generate the host instructions with the same launch arguments plus `--print-policy`. This keeps the method signature in view even when tool discovery is incomplete. Confirm registration, first-call validity and question relevance separately.

Check the dedicated mode through temporary installed-ZIP stdio, including invalid launches, cross-job isolation, pending holds, denied tools and default behavior afterward. Check README local links against actual archive members. Historical evidence stays outside ZIPs at the pinned reference commit. Keep acceptance checks and model trials separate.

## Architecture rationale

Blending local text guesses, semantic choices and permission gates can displace a contextual decision. Repeatedly injecting a long diagnostic brief also consumes attention. The host already has context. It supplies at most three unresolved observations, upstream first, without raw prompts, rationale or guessed user traits. A single read-only boundary applies human policy and recommends at most one question. No detector or second model participates in routing.

An earlier design required two output labels. This could duplicate draft work and distract from reporting the gap. Keep that comparison private and transmit only its verdict with the affected decisions.

```mermaid
flowchart LR
    C[Host context and user evidence] --> X[Compare finished outputs for the same brief]
    X --> B[Basis only: given, delegated, shared or open]
    B --> O[Ordered gaps and deliverable impact]
    O --> R[unsaid_route + saved phase policy]
    P[Same-job pending ledger snapshot] --> R
    R --> E[Check upstream evidence first]
    R --> Q[One question recommendation or null]
    R --> H[Scoped dependent holds]
    R --> I[Continue independent work]
    Q --> Host[Host asks via verified channel]
    Host --> L[Existing job / decision / revision reply flow]
    L --> C
```

Permission always retains its own hold. A source-check recommendation is not resolution. Pending same-job questions retain their slot without repetition. Replies are interpreted narrowly through the existing ledger, never as reusable authorization. New jobs and changed revisions receive no inherited permission. Below-threshold agent preferences get only cheap reversible samples. Settlement or delegation needs user evidence, including a current reference. Missing instructions are not delegation. Research does not infer private tastes.

The portable skill and AGENTS block carry the same concise policy, useful without runtime tools. Hooks cannot infer host observations and retain their existing gate, brief and reply contracts. The v2 `unsaid_analyze` and local detection contracts remain diagnostic options. No keyword patch, new profile, service or model-specific branch is introduced.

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
