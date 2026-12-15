# Changelog

## Documentation and research · 2026-12-15

- Publish [Study 12](https://github.com/detasar/unsaid/tree/834566202b34cc434715f33517ac277e4f6b2279/research/intervention-12) on equal contact budgets, voluntary interruptions and paired delivery checks across four models. Include the incomplete panels and separate the exploratory replays. Keep 0.2.0 unchanged.
- Publish [Study 11](https://github.com/detasar/unsaid/tree/b23e8ebfa55b3ef3fc235a5d4a990c6e2c61be28/research/delivery-11) with paired file checks, a four-model comparison, Luna follow-ups and a blind review exercise. The released skill and plugin are unchanged.
- Show how one question changes a board presentation on the homepage, with separate desktop and mobile illustrations.
- Separate the [quickstart](docs/README.md), [examples](docs/examples.md) and [host reference](docs/reference.md) from the homepage. Add a [repository map](CONTRIBUTING.md#repository-map).
- Index the [research record](research/README.md), including the separate Focus experiment and its scoring limitations.
- Preserve 0.2.0 download bytes by building from the [original manuals](scripts/manual/README.md). Keep the runtime, skill and AGENTS.md policy unchanged.

## 0.2.0 — experimental release candidate (2026-12-12)

- Prefer complete regional action matches over wildcard coverage across conjunctions, preserving independent sends and recipient-list identity.
- Reject explicitly invalid MCP reply-poll job IDs; order contextual host questions by dependency within priority tiers while retaining every local obligation and gate precedence.
- Share recognized risk-action spans across coordination and scope assignment, preserving local holds before optional host extensions.
- Add bounded optional contextual `host_gaps` to MCP analysis under the existing human stage policy, with whole-batch validation and provenance.
- Route both hook consumers by validated top-level job/decision tags, including replies; malformed scope never falls through to other jobs.
- Compare the full normalized question/action contract on revision replay, reject stale enqueues and notify only newly inserted pending questions with strict boolean flags.

- Prepare versioned, uncompressed deterministic archives in `dist/v0.2.0/` and preserve legacy bytes. Pin CI to Ubuntu 24.04 and supported Python 3.9, 3.11 and 3.13.
- Document phase profiles (schema version 1), decision-scoped replies, host activation boundaries and real channel requirements.
- Preserve distinct consequential action holds across detection, CLI/MCP and hook briefs with bounded overflow. Keep one visible question at a time.
- Skip automatic critic work when the host owns or blocks SIGALRM and retain the caller's mask. Make simulated SQLite commit-failure recovery portable to Python 3.9.
- IntentSift is the deprecated predecessor. Earlier measured figures below are historical Unsaid 0.1.0-era evidence, not measurements of this candidate. AI-simulated UX is not a human study.
- Link the release diagnostics, frozen experimental observations, chart and companion preprint. Keep historical benchmark scores labeled by version.


## Unsaid `0.1.0` — 2026-12-10 (`unsaid` orphan branch)

Clean-slate architectural rebuild focused on decoupled detection, Value-of-Information triage, zero-freeze async channels, and zero-bloat prompts:

- **Faz 3 — Public Release at [`https://github.com/detasar/unsaid`](https://github.com/detasar/unsaid) (`v0.1.0`):**
  - Tracked deterministic `dist/` ZIP archives (`unsaid-skill.zip`, `unsaid-plugin.zip`, `unsaid-agents-md.zip`, `SHA256SUMS.txt`) and added GitHub Actions CI (`.github/workflows/ci.yml`) running all `29` offline unit tests + archive reproducibility checks across Python `3.9`, `3.11`, and `3.13`.
- **Faz 2C — Full 50-Task 5-Benchmark Scientific Proof & Structural Fixes (`Gemini Pro` + Apple M5 `gpt-oss:20b` hook):**
  - Fixed two root causes surfaced by the partial `24/50` v1 checkpoint (`eval/results/LITERATURE_50_REPORT.md`): (1) updated `skills/unsaid/SKILL.md` and `integrations/AGENTS.md` so objective/semantic forks (*any* vs *minimum/shortest*) are never collapsed into silent coding guesses; (2) made `CounterfactualCritic`/`analyze_prompt` timeout configurable via `UNSAID_TIER1_TIMEOUT` defaulting to `12.0s` (with `15s` Antigravity `PreInvocation` hook timeout), eliminating `27/50 (54%)` local `gpt-oss:20b` timeouts (`0/50` timeouts in v2).
  - Re-ran the zero-leakage 50-task held-out suite (`eval/literature_50.json`: ClarifyCodeBench 10, CLAMBER 10, AskBench 10, FalseQA 10, AmbigQA 10; `50/50` ok): Unsaid Full Plugin reached **`36/50 (72.0%)`** (`Update/WrongFlip = 9/1`, exact two-sided McNemar **`p = 0.0215`**) and Unsaid Skill reached **`33/50 (66.0%)`** (`6/1`, `p = 0.1250`) vs Baseline **`28/50 (56.0%)`**, while keeping False-Friction identical to Baseline (`2/18 = 11.1%`). Offline unit suite: **`29/29`** passing.
- **Faz 2B — Simulated Human UX Pilot (`Gemini Pro` + Apple M5 `gpt-oss:20b` hook):**
  - Added 12 realistic bilingual pilot tasks (`pilot/simulated_ux_cases.json`, `P01..P12`) and interactive paired runner (`eval/simulate_ux_pilot_workflow.py`) explicitly labeled as AI persona simulation (not real human participants).
  - Blind busy-human UX judge scored Unsaid Full Plugin at **`10/12` (83.3%) Hit**, **`0/12` (0.0%) Annoying**, **`0.67` avg questions**, **`9/12` (75.0%) saved rework**, and **`4.58/5` usability** vs Baseline **`5/12` (41.7%) Hit**, **`4/12` (33.3%) Annoying**, **`2.33` avg questions**, **`7/12` (58.3%) saved rework**, and **`3.08/5` usability** (`pilot/SIMULATED_UX_PILOT_REPORT.md`).
- **Faz 2A (`SKILL.md` v2, Installer, Reproducible `dist/`, Live UX Pilot Kit):**
  - Updated `skills/unsaid/SKILL.md` (13 lines) with silent Turn-2 repair and anti-meta-bloat rules; `Gemini Pro` re-verification (`eval/results/REPAIR_MEMORY_V2_REPORT.md`) improved Turn-2 clean repair `1/3 -> 2/3` and No-Defensive-Bloat `1/3 -> 2/3` while keeping `3/3` fresh-session `.unsaid/MEMORY.md` retention and `3/3` false-premise resistance.
  - Added cross-host installer (`unsaid/installer.py`), CLI commands (`install`, `uninstall`, `status`), and fenced `integrations/AGENTS.md` + `integrations/README.md` covering `antigravity`, `codex`, `claude`, `agents-md`, and `ollama`.
  - Added deterministic ZIP builder (`scripts/build_dist.py`) generating reproducible `dist/unsaid-skill.zip`, `dist/unsaid-plugin.zip`, `dist/unsaid-agents-md.zip`, and `dist/SHA256SUMS.txt`.
  - Added Live Human UX Pilot module (`unsaid/pilot.py`), `unsaid pilot log|report`, and `pilot/UX_PILOT_PROTOCOL.md`, plus `tests/test_installer.py` and `tests/test_packaging_and_pilot.py` (`26/26` unit tests passing).
- **Faz 1 v2 (Non-Poisoning Brief, `.unsaid/MEMORY.md` Sync, Algorithm Puzzle Guard):**
  - Rewrote `unsaid/brief.py` as advisory-only (hiding weak-model guessed defaults under `medium`/`high` sensitivity) and added contextual algorithm-puzzle exemption in `unsaid/detector.py`; `Gemini Pro` `pro16` v2 (`eval/results/GEMINI_PRO_V1_VS_V2_REPORT.md`) reached `15/16` Skill, `14/16` Plugin, `4/4` `clarifycode`, and `5/6` 0-byte quiet restraint.
  - Added automatic `0o600` `.unsaid/MEMORY.md` export/sync in `unsaid/ledger.py`.
- **Core engine (`unsaid/`):** Added frozen dataclasses (`models.py`), Value-of-Information triage (`voi.py`), privacy-hardened SQLite Intent Ledger (`ledger.py`), two-tier TR/EN ambiguity & repair detector (`detector.py`), 0-byte-when-clear dynamic brief (`brief.py`), local macOS watch + 1-tap Telegram Inline Keyboard channels (`channels.py`), stdio MCP server (`mcp_server.py`), and human CLI (`cli.py`).
- **Lean skill (`skills/unsaid/SKILL.md`):** Condensed canonical skill below 30 lines, eliminating instruction bloat and format regressions.
- **Cross-host hooks (`hooks/`, `plugins/`):** Added Antigravity (`PreInvocation`, `PreToolUse`) and Codex/Claude (`UserPromptSubmit`, `PostToolUse`, `PreToolUse`) hooks that actually parse `stdin` prompts and inject arrived async replies into active turns.
- **Benchmark & tests (`eval/`, `tests/`):** Added 60 bilingual (30 TR + 30 EN) benchmark cases across `clear`, `ambiguous`, `repair`, and `async_split`, plus comprehensive offline unit tests.

### Historical Lineage (Preserved in Git)
- `v0.2.0-exp-archive` (`detection-first` @ `c491754`): Archived experimental IntentSift R2 / delivery-repair candidate and qualification studies.
- `v0.1.0` (`main` @ `e7b4818`): Published initial IntentSift release.
