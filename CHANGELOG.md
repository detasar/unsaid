# Changelog

## 0.5.0 — experimental candidate (2026-12-13)

- Distinguish a conventional default from evidence that settles the owner's choice. Check what would change if the same request served another plausible use. Report the impact before applying the saved question threshold.
- Keep the compact observation schema. Preserve required facts, explicit permission, pending holds, phase settings and the single-question policy.
- Add opt-in `mcp --route-session` for read-only routing without a reusable job identifier. Use `--route-job` for durable named work.
- Distinguish the installed plugin manifest version from the inspecting runtime in host status.
- Preserve the complete 0.4.0 record and add the separate follow-up experiment under research/v0.5.0.

## 0.4.0 — experimental local candidate (2026-12-13)

- Replace the experimental route transport in both MCP modes with a required basis and ordered observations. Drafts stay with the host.
- Validate open comparisons and reject unresolved preferences under closed bases. Keep fact, evidence, permission and pending contracts intact.
- Anchor impact to deliverable change and return basis plus decision impact for inspection.
- Add `mcp --print-policy` for hosts that need the exact argument shape alongside their instructions. It reads no profile and starts no server.
- Preserve request IDs on malformed parameter objects. Consolidate pending and current holds per key while keeping the stronger permission requirement.
- Synchronize the compact policy and package instructions, add offline consumer checks and advance current metadata and default builds to 0.4.0.
- Preserve prior artifacts and diagnostic behavior. The separate study records exploratory results. This candidate remains experimental.

## 0.3.0 — experimental candidate (2026-12-13)

- Add opt-in native `mcp --route-job JOB_ID`: one host-owned lifetime scope, only read-only routing with stage/observations, strict rejection of client job fields and other tools. Ordinary multi-job MCP remains unchanged.
- Include dedicated native setup in the distributed README, repair out-of-ZIP reference links, and qualify evidence checks by phase strategy. Verify with installed-ZIP stdio and packaged-link tests.

- Add one read-only, model-neutral `unsaid_route` MCP boundary for strict upstream host observations: facts, preferences and permissions stay distinct under saved phase policy.
- Recommend at most one question; retain pending same-job and permission holds, source checks before downstream questions, and independent work. No detection, model invocation, delivery, settlement or new storage on this route.
- Make the synchronized standalone skill and AGENTS policy use this path. Check use and current references before surface choices; ground settlement/delegation in user evidence, keep tiny work cheap and ask only the remaining material contrast.
- Keep v2 analysis, local detector and both hook contracts intact. Document skill + MCP installation and optional diagnostic hooks.
- Prepare metadata, package inventory, default `dist/v0.3.0/` build and CI for local candidate builds. Preserve 0.2.0 release bytes and evidence; no archives, publication or new model results are supplied by this change.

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
