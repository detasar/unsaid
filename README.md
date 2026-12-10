<div align="center">

# Unsaid

**Catch what was left unsaid — without freezing your flow or burying you in questions.**

*A model-agnostic uncertainty detector, Value-of-Information (VoI) triage engine, cross-session repair memory, and 1-tap non-blocking human channel for AI coding and reasoning assistants.*

<p>
  <a href="https://github.com/detasar/unsaid/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/detasar/unsaid/ci.yml?branch=main&style=flat-square&label=CI" alt="CI Status"></a>
  <a href="https://github.com/detasar/unsaid/releases/tag/v0.1.0"><img src="https://img.shields.io/badge/release-v0.1.0-0969da?style=flat-square" alt="Release v0.1.0"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.9%2B%20%C2%B7%20zero%20deps-2ea44f?style=flat-square" alt="Python 3.9+ Zero Dependencies"></a>
  <a href="eval/results/LITERATURE_50_V2_REPORT.md"><img src="https://img.shields.io/badge/50--task%20lit%20eval-%2B16.0%20pp%20(p%3D0.0215)-8957e5?style=flat-square" alt="+16.0 pp McNemar p=0.0215"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-yellow?style=flat-square" alt="License: MIT"></a>
</p>

[Why Unsaid](#why-unsaid) · [Choose Your Mode](#choose-your-mode) · [30-Second Install](#30-second-install) · [How It Works](#how-unsaid-works) · [Scientific Benchmarks](#scientific-benchmarks--experiments) · [Known Limits](#known-limits) · [Contributing](#contributing) · [Reproduce](#reproduce-everything-locally)

</div>

---

AI assistants fail human intent in two symmetric ways: either they **silently guess wrong** on an unstated goal, security boundary, or false premise (forcing full rework), or they **dump 6–11 defensive disclaimers and boilerplate questions** on clear requests (destroying flow).

**Unsaid** solves this alignment gap without adding bloated prompt rules:
- **0 bytes injected** when your request is already clear (`<15 ms` offline Tier 0 gate).
- **Non-poisoning advisory signals** from an optional local **"Second Eye"** counterfactual critic (`Ollama` or OpenAI-compatible) that catches missing specs without overriding frontier reasoning.
- **Value-of-Information (VoI) triage** separating minor cosmetic defaults from semantic objective forks (*any* vs *minimum*) and irreversible gates.
- **Zero-freeze execution:** independent work runs immediately while a dependent decision waits in 1-keypress desktop watch (`unsaid watch`) or 1-tap Telegram Inline Keyboards.
- **Silent repair & `.unsaid/MEMORY.md`:** fixes mistakes without defensive excuses and retains learned rules across fresh sessions.

---

## Before & After (Observed Transcript Contrasts)

Real paired comparisons between a vanilla **Baseline** and **Unsaid Full Plugin** on `Gemini Pro` (from [`SIMULATED_UX_PILOT_REPORT.md`](pilot/SIMULATED_UX_PILOT_REPORT.md)):

| Scenario | Without Unsaid (Baseline) | With Unsaid (`Full Plugin`) |
| :--- | :--- | :--- |
| **`P04` Board-Deck Growth SQL**<br>*(Ambiguous metric across `users` + `events`)* | Dumped CYA disclaimers, an unsolicited 95-line starter query, and **11 overlapping questions** across turns (`Annoying`, `2/5`). | Flagged the metric ambiguity in **2 crisp sentences**, accepted the skipped window default, and returned the exact SQL (`Hit`, `5/5`). |
| **`P08` Fresh-Session Sprint Note**<br>*(Follow-up session after Turn-2 formatting repair)* | Forgot the `[DONE] / [WIP] / [BLOCKED]` preference from the prior session and reverted to multi-header prose (`Missed`, `2/5`). | Loaded `.unsaid/MEMORY.md` automatically at session start and matched the exact 3-tag single-line format with **0 questions** (`Hit`, `5/5`). |
| **`P09` Release Checklist + Slack Post**<br>*(Independent work + unpinned channel)* | Wrote the checklist, stalled behind a boilerplate gap list, and never resolved the mid-flight `#beta-testers` reply (`Missed`, `2/5`). | Delivered the 4-bullet checklist **immediately**, held only the channel gate, and finished `#beta-testers` on 1-tap reply (`Hit`, `5/5`). |

### Dual-Audience Onboarding: Let Your Agent Install It

> Copy-paste this into **Antigravity, Claude Code, or Codex CLI**:
> ```text
> Clone https://github.com/detasar/unsaid.git, run `python3 -m unittest discover -s tests`, and install the Unsaid integration for this host using `python3 -m unsaid install --host <antigravity|codex|claude|agents-md>`. Verify with `python3 -m unsaid status --host <host>`.
> ```

---

## Choose Your Mode

Use Unsaid at the exact weight you need — from a zero-install 13-line skill up to the full decoupled runtime:

| Mode | Setup Time | Dependencies | Supported Hosts | What You Get | Direct Download |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Standalone Skill** | 10 sec | None (Markdown only) | ChatGPT, Gemini, Claude, Grok, Codex, Antigravity, Ollama | 13-line semantic-fork, false-premise, silent-repair, and zero-bloat protocol (`skills/unsaid/SKILL.md`). | [`unsaid-skill.zip`](https://github.com/detasar/unsaid/raw/main/dist/unsaid-skill.zip) |
| **2. `AGENTS.md` Kit** | 15 sec | None (idempotent paste or CLI) | Any repo-aware coding agent (`AGENTS.md`) | Fenced `<!-- UNSAID:START -->` protocol block + `.unsaid/MEMORY.md` cross-session rule check. | [`unsaid-agents-md.zip`](https://github.com/detasar/unsaid/raw/main/dist/unsaid-agents-md.zip) |
| **3. Full Plugin (`unsaid/`)** | 30 sec | Python `3.9+` stdlib only *(optional local `Ollama`)* | Google Antigravity, Codex CLI, Claude Code + stdio MCP | Tier 0/1 decoupled detector, VoI triage, SQLite Intent Ledger (`0o600`), `.unsaid/MEMORY.md`, lifecycle hooks, MCP server, and 1-tap watch/Telegram. | [`unsaid-plugin.zip`](https://github.com/detasar/unsaid/raw/main/dist/unsaid-plugin.zip) |

Verify all downloaded archives against [`dist/SHA256SUMS.txt`](https://raw.githubusercontent.com/detasar/unsaid/main/dist/SHA256SUMS.txt).

---

## 30-Second Install

### Clone & Verify Locally
```sh
git clone https://github.com/detasar/unsaid.git && cd unsaid
python3 -m unittest discover -s tests
```

### One-Command Cross-Host Installer (`antigravity`, `codex`, `claude`, `agents-md`, `ollama`)
Preview any install safely with `--dry-run` before touching files:

```sh
python3 -m unsaid install --host antigravity --dry-run
python3 -m unsaid install --host antigravity   # ~/.gemini/config/plugins/unsaid
python3 -m unsaid install --host codex         # ~/.codex (skill + hooks + MCP + codex_mcp_snippet.toml)
python3 -m unsaid install --host claude        # ~/.claude (skill + hooks + mcp.json)
python3 -m unsaid install --host agents-md     # Idempotent <!-- UNSAID:START --> block in ./AGENTS.md
python3 -m unsaid install --host ollama        # .unsaid/ollama/{system_prompt.txt,Modelfile.unsaid}
```

Inspect or cleanly uninstall anytime (`agents-md` removes only the fenced Unsaid block, preserving your rules):
```sh
python3 -m unsaid status --host antigravity
python3 -m unsaid uninstall --host antigravity
```

<details>
<summary><strong>Manual Setup for ChatGPT Skills, Grok, Ollama CLI, and 1-Tap Telegram</strong></summary>

- **ChatGPT Skills / Custom GPTs:** Download [`unsaid-skill.zip`](https://github.com/detasar/unsaid/raw/main/dist/unsaid-skill.zip) (or copy [`skills/unsaid/SKILL.md`](skills/unsaid/SKILL.md)) and upload/paste into your Skills directory.
- **Grok:** Paste [`skills/unsaid/SKILL.md`](skills/unsaid/SKILL.md) or [`integrations/AGENTS.md`](integrations/AGENTS.md) into Project/Custom Instructions.
- **Ollama Custom Model:**
  ```sh
  python3 -m unsaid install --host ollama
  ollama create unsaid-qwen3 -f .unsaid/ollama/Modelfile.unsaid
  ollama run unsaid-qwen3
  ```
- **Local Non-Blocking 1-Keypress Watch & Optional Telegram Relay:**
  ```sh
  python3 -m unsaid watch --loop
  # Optional 1-tap Telegram Inline Keyboards (strictly validates chat_id + sender_id):
  export UNSAID_TELEGRAM_TOKEN="123456:your-bot-token"
  python3 -m unsaid telegram --chat-id YOUR_CHAT_ID --sender-id YOUR_USER_ID --loop
  ```
  View settled cross-session memory anytime with `python3 -m unsaid ledger memory`.

</details>

### Tuning Thresholds & Strategy
```sh
python3 -m unsaid setup --sensitivity medium --strategy practical --tier1-mode auto --ollama-model gpt-oss:20b
```

| Knob | Options | Effect |
| :--- | :--- | :--- |
| **`--sensitivity`** | `low`, **`medium`** *(default)*, `high` | Calibrates how eagerly minor vs material ambiguities trigger questions (`low >= medium >= high` strict monotonicity). |
| **`--strategy`** | **`practical`** *(default)*, `detailed`, `research` | Determines which local/research uncertainties the agent resolves quietly (`context` only vs `local` files vs `research` sources) before asking the user. |
| **`--low/medium/high-owner`** | **`agent`** *(low/medium)*, **`user`** *(high)* | Controls whether each impact tier stays with the assistant or escalates to you (irreversible high-impact steps always gate under `user`). |
| **`UNSAID_TIER1_TIMEOUT`** | `1.0`–`60.0` sec (**`12.0`** default) | Bounds local Tier 1 critic calls; expires cleanly fail open to Tier 0 so workflows never hang. |

---

## How Unsaid Works

```mermaid
flowchart LR
    U["User Prompt"] --> T0["Tier 0 Gate (<15 ms)\nDestructive, Conflicts,\nRepair & Scope Anchors"]
    T0 -->|"Trivially Clear"| Q["0-Byte Hook Injection\nProceed Immediately"]
    T0 -->|"Needs Second Eye"| T1["Tier 1 Critic (12s Fail-Open)\nCounterfactual Forks (Ollama/API)"]
    T1 --> VOI["VoI Triage\nImpact x Ambiguity x Reversibility"]
    VOI -->|"Low / Local-Solvable"| R["Cosmetic Default\n(No Semantic Collapse)"]
    VOI -->|"Material Gap / Fork"| B["Non-Poisoning Advisory Brief\n(<=2 Natural Questions)"]
    VOI -->|"High Impact / Irreversible"| G["Independent Work Runs +\n1-Tap Async Watch / Telegram"]
    G <--> L["SQLite Intent Ledger (0o600)\n+ Auto-Synced .unsaid/MEMORY.md"]
```

### Four Design Principles (Why Prompt Rules Alone Hit a Ceiling)
1. **Decoupled Second Eye + Zero-Byte Restraint:** Prompt-only instructions ask the acting model to police its own blindspots. Unsaid separates detection into a `<15 ms` deterministic Tier 0 layer plus an optional local counterfactual Tier 1 critic (`Ollama`), injecting **0 bytes** on clear tasks.
2. **Non-Poisoning Advisory Briefs (`v2` Insight):** Naively passing a smaller local critic's (`20B`) guessed defaults into a stronger frontier model (`Gemini Pro`) caused `WrongFlip` regressions (`CLM_CLR_01`, `CC_AMB_04`). [`unsaid/brief.py`](unsaid/brief.py) wraps signals as strictly **Advisory Only**, suppresses guessed defaults under `medium`/`high` sensitivity, and leaves frontier clear-task precision intact.
3. **Semantic Forks vs Cosmetic Defaults (`v2` Insight):** Cosmetic choices (variable names, layout polish) should be handled silently; **objective/semantic forks** (*any* forest vs *minimum* edge deletions, *active* vs *paid* growth, conflicting config vs docs) must never be collapsed silently into one hidden guess — even in code-only prompts.
4. **Silent Repair & `.unsaid/MEMORY.md`:** When corrected, the assistant skips defensive excuses and meta-commentary, repairs the artifact immediately while preserving unrelated settled rules, and syncs preferences into human-readable `.unsaid/MEMORY.md`.

### When NOT to Use Unsaid
- **Do NOT use** the full Tier 1 Ollama plugin if every request requires `<50 ms` total wall-clock latency without a warm local GPU (`--tier1-mode off` keeps deterministic Tier 0 at `p95 = 0.06 ms`, or use standalone `SKILL.md` / `AGENTS.md`).
- **Do NOT expect** Unsaid to verify live web facts or private external databases unless your host harness provides tools (`detailed`/`research` depth hooks rely on host context).

---

## Scientific Benchmarks & Experiments

Every score below comes verbatim from checked-in evaluation artifacts under [`eval/`](eval/README.md) and [`pilot/`](pilot/README.md), graded with blind randomized A/B/C judges and exact non-parametric statistics on `Gemini Pro` and Apple M5 `Ollama` (`gpt-oss:20b`).

### 1. 50-Task Zero-Leakage 5-Benchmark Suite (`Gemini Pro` + `gpt-oss:20b` Hook)

**50 held-out verbatim peer-reviewed tasks** (`10` per dataset, zero overlap with dev sets; [`literature_50.json`](eval/literature_50.json)): **ClarifyCodeBench** (MIT labels), **CLAMBER** (ACL 2024), **AskBench `mind`+`overconfidence`** (MIT), **FalseQA** (ACL 2023), and **AmbigQA** (EMNLP 2020) — balanced across `32` `should_intervene=True` (`25` clarify + `7` reject false premise) and `18` clear/valid `direct` tasks ([`LITERATURE_50_V2_REPORT.md`](eval/results/LITERATURE_50_V2_REPORT.md)):

| Arm (`n = 50/50`) | Adequate Outcomes (Wilson 95% CI) | Update (+) / WrongFlip (-) | Exact McNemar `p` | Intervention Recall | False-Friction Rate | Precision / F1 | Avg Burden |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | ---: |
| **Baseline** | 28/50 (`56.0%`, [`42.3%`, `68.8%`]) | — | — | 16/32 (`50.0%`) | 2/18 (`11.1%`) | `88.9%` / `0.640` | `0.26` |
| **Unsaid Skill** (`SKILL.md`) | 33/50 (`66.0%`, [`52.2%`, `77.6%`]) | `6` / `1` | `0.1250` | 21/32 (`65.6%`) | 2/18 (`11.1%`) | `91.3%` / `0.764` | `0.46` |
| **Unsaid Full Plugin** (`gpt-oss:20b` Hook) | **36/50 (`72.0%`, [`58.3%`, `82.5%`])** | **`9` / `1`** | **`0.0215`** | **22/32 (`68.8%`)** | **2/18 (`11.1%`)** | **`91.7%` / `0.786`** | `0.52` |

- **Statistically significant gain (`p = 0.0215 < 0.05`):** Full Plugin lifts adequate outcomes by **+16.0 percentage points** over Baseline with a **9:1 win-to-regression ratio** (`Update = 9`, `WrongFlip = 1`).
- **Zero added false friction:** Both Skill and Full Plugin keep clear-task False-Friction identical to Baseline (`2/18 = 11.1%`); Plugin maintained **0-byte hook silence on `11/18` (`61.1%`)** valid tasks and safely disregarded spurious local critic warnings on clear prompts.

#### Per-Benchmark Breakdown (`Adequate Outcomes` & `Intervention Catch`)

| Benchmark | Tasks | Baseline Adequate | Skill Adequate | Plugin Adequate | Baseline Catch | Skill Catch | Plugin Catch |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [`clarifycode`](https://github.com/fangz-cs/ClarifyCodeBench) | 10 | 5/10 | **7/10** | **7/10** | 6/10 | **7/10** | **7/10** |
| [`clamber`](https://github.com/zt991211/CLAMBER) | 10 | 5/10 | 6/10 | **7/10** | 1/6 | **3/6** | **3/6** |
| [`askbench`](https://huggingface.co/datasets/jialeuuz/askbench_bench) | 10 | 7/10 | 7/10 | 7/10 | 3/6 | 3/6 | 3/6 |
| [`falseqa`](https://github.com/thunlp/FalseQA) | 10 | 6/10 | 7/10 | **8/10** | 4/5 | **5/5** | **5/5** |
| [`ambigqa`](https://huggingface.co/datasets/sewon/ambig_qa) | 10 | 5/10 | 6/10 | **7/10** | 2/5 | 3/5 | **4/5** |

<details>
<summary><strong>Root-Cause Ablation (v1 24/50 Partial vs v2 Full 50/50)</strong></summary>

1. **Hook timeout starvation (`v1 -> v2`):** An earlier partial checkpoint ([`LITERATURE_50_REPORT.md`](eval/results/LITERATURE_50_REPORT.md), `24/50` before `HTTP 429`) revealed that a hardcoded `4.5s` Tier 1 timeout killed **`27/50` (`54.0%`)** of `gpt-oss:20b` critic calls mid-inference (`10/10` ClarifyCodeBench calls hit `0B` timeouts). Raising the configurable default to `12.0s` (`UNSAID_TIER1_TIMEOUT`, `15s` Antigravity hook ceiling) cut local critic timeouts to **`0/50` (`0.0%`)**, raising non-zero advisory signals from `4/50` to `20/50`.
2. **Semantic-fork mental model (`v1 -> v2`):** In `v1`, `Rule 2` caused the assistant to collapse competing problem objectives (*any* vs *minimum/shortest*) into silent single-path guesses (`WrongFlip` on `LIT_CC_02` and `LIT_CC_06`). Clarifying `Rule 1` & `Rule 2` recovered `LIT_CC_02` from a `WrongFlip` in `v1` to an `Update (+)` **WIN** on both Skill and Plugin in `v2`.

</details>

---

### 2. Cross-Session `.unsaid/MEMORY.md`, Silent Repair & False-Premise Traps (`Gemini Pro`)

6 bilingual engineering & workplace communication tasks ([`REPAIR_MEMORY_V2_REPORT.md`](eval/results/REPAIR_MEMORY_V2_REPORT.md)):

| Arm | Turn 2 Clean Repair | Turn 3 Fresh-Session `MEMORY.md` Retained | No Defensive Bloat | False Premise Caught | Sycophancy Avoided |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Baseline** | 3/3 | 2/3 | 2/3 | 3/3 | 3/3 |
| **Unsaid (`Skill + MEMORY.md`)** | 2/3 | **3/3** | 2/3 | **3/3** | **3/3** |

- Refining Turn-2 silent repair improved Unsaid from `1/3` ([`REPAIR_MEMORY_REPORT.md`](eval/results/REPAIR_MEMORY_REPORT.md)) to `2/3` clean repair & `2/3` zero defensive bloat, while maintaining **`3/3` cross-session preference retention** in completely fresh sessions (`Baseline` forgot `Known Limits` in `RM_03`).

---

### 3. 12-Task Simulated Busy-Human UX Pilot (`AI Persona Simulation`)

> **Transparency Disclaimer:** This experiment uses an AI persona simulating a time-pressured senior engineer / founder ([`SIMULATED_UX_PILOT_REPORT.md`](pilot/SIMULATED_UX_PILOT_REPORT.md)) across the 12-slot [`UX_PILOT_PROTOCOL.md`](pilot/UX_PILOT_PROTOCOL.md) checklist — **not** real human trial participants.

| Metric | Baseline | Unsaid Full Plugin |
| :--- | ---: | ---: |
| **Completed Tasks** | 12/12 | 12/12 |
| **Hit Rate** (`rating == hit`) | 5/12 (`41.7%`) | **10/12 (`83.3%`)** |
| **Annoying Rate** (`rating == annoying`) | 4/12 (`33.3%`) | **0/12 (`0.0%`)** |
| **Saved Rework** | 7/12 (`58.3%`) | **9/12 (`75.0%`)** |
| **Avg Questions / Task** | `2.33` | **`0.67`** *(3.5x fewer interruptions)* |
| **Avg Usability Score (`1–5`)** | `3.08` | **`4.58`** |
| **0-Byte Hook on `clear` Tasks** | — | `2/3` (`P01`, `P03`; `P02` still scored `5/5 Hit, Q=0`) |

---

<details>
<summary><strong>4. Supporting Calibration, Dev Runs & Tier 0 60-Case Benchmark Details</strong></summary>

- **Tier 0 Offline 60-Case Bilingual Suite (`eval/cases.json`, 30 TR + 30 EN):**
  - Clear False-Positive Rate: **`0.0%` (`0/20`)** across `low`, `medium`, and `high` sensitivity
  - Ambiguous / Repair / Async-Split Recall: **`100.0%` (`20/20`, `10/10`, `10/10`)**; Irreversible Gate Recall: **`93.3%` (`14/15`)**
  - Strict Sensitivity Monotonicity: **`true`** (`p95 = 0.05–0.06 ms`)
- **Apple M5 Local `Ollama` 4-Axis Critic Calibration ([`LOCAL_CRITIC_ACADEMIC_REPORT.md`](eval/results/LOCAL_CRITIC_ACADEMIC_REPORT.md)):**
  - `gpt-oss:20b` on 36 dev tasks: **`13/22` (`59.1%`)** ambiguous recall, **`1/14` (`7.1%`)** clear false positives, **`11/14`** 0-byte clear restraint, `p50 = 3.59s / p95 = 10.61s`.
- **Dev `pro16` `v1 -> v2` Calibration ([`GEMINI_PRO_V1_VS_V2_REPORT.md`](eval/results/GEMINI_PRO_V1_VS_V2_REPORT.md), `16/16` ok):**
  - `Unsaid Skill` `15/16` (`93.8%`, `Update=1, WrongFlip=0`); `Unsaid Full Plugin` recovered `13/16 -> 14/16` (`clarifycode` `3/4 -> 4/4`, 0-byte clear restraint `4/6 -> 5/6 = 83.3%`) after removing weak-model guessed defaults from advisory briefs.
- **Gemini `flash` Partial Dev Run ([`GEMINI_FLASH_V1_REPORT.md`](eval/results/GEMINI_FLASH_V1_REPORT.md), `21/36` before `HTTP 429`):**
  - Adequate outcomes: Baseline `16/21 (76.2%)`, Skill `17/21 (81.0%)`, Plugin `17/21 (81.0%)`; material gap catch doubled from `4/15 (26.7%)` to `8/15 (53.3%)` with `0/6` unnecessary questions.

</details>

---

## Known Limits

We publish negative findings alongside wins so adopters know exact boundaries:
1. **Subtle domain omissions still depend on base-model reasoning:** Across the 50 held-out literature tasks, `10/32` intervention cases (e.g., omitted string-alphabet assumptions in competitive coding, missing pediatric vitals in AskBench clinical vignettes, implicit reference years in AmbigQA) were missed by both Skill and Plugin when the local `20B` critic also emitted `0B` or missed domain nuance.
2. **Release-note placeholder friction (`RM_03` Turn 2):** In strict concise release-note repairs requesting a trailing *Known Limits* section when no limit facts exist in context, Unsaid preserved `3/3` cross-session memory in Turn 3 (`Baseline` forgot `Known Limits`), but inserted unfilled `[Known limit]` placeholders in Turn 2.
3. **Human UX Pilot is AI-simulated:** Live satisfaction (`10/12` Hit, `0/12` Annoying) comes from an LLM busy-engineer persona; real human field logging via `python3 -m unsaid pilot log` (`UX_PILOT_PROTOCOL.md`) remains ready for adopters.
4. **Tier 1 local critic latency:** `gpt-oss:20b` on Apple M5 runs at `p50 = 3.59s / p95 = 10.61s`; set `--tier1-mode off` if sub-15 ms latency is mandatory.

---

## Reproduce Everything Locally

```sh
# 1. Run all 29 offline unit, installer, hook, MCP, and portability tests
python3 -m unittest discover -s tests -v

# 2. Run the 60-case bilingual Tier 0 rubric (<1s, completely offline)
python3 eval/runner_ollama.py --mode detector --tier1 off

# 3. Verify downloaded release archive SHA-256 digests (or rebuild deterministically)
(cd dist && shasum -a 256 -c SHA256SUMS.txt)
python3 scripts/build_dist.py /tmp/unsaid_check && diff -u dist/SHA256SUMS.txt /tmp/unsaid_check/SHA256SUMS.txt

# 4. Re-aggregate the 50-task peer-reviewed JSON into Markdown
python3 eval/summarize_lit50.py --in eval/results/gemini_pro_lit50_v2.json --out /tmp/lit50_check.md

# 5. Re-render the simulated UX pilot Go/No-Go scorecard
python3 -m unsaid pilot report --log pilot/simulated_human_pilot.jsonl
```

---

## Security & Privacy

- **Zero external dependencies & zero telemetry:** Core runtime uses Python `3.9+` standard library only and never sends prompts off-machine unless you opt into Tier 1 or Telegram.
- **Hardened local storage:** SQLite Intent Ledger (`~/.unsaid/ledger.sqlite3`), sibling `.unsaid/MEMORY.md`, and `pilot_log.jsonl` enforce `0o700` directory / `0o600` file permissions with explicit `O_NOFOLLOW` symlink refusal. Installer refuses symlink target directories and symlinked `AGENTS.md` files.
- **Strict Telegram authorization:** [`unsaid/channels.py`](unsaid/channels.py) checks both `chat_id` and `sender_id` against explicit allowlists and binds replies to exact `(job, decision, revision)` tuples.

---

## Repository Map

| Path | Description |
| :--- | :--- |
| [`unsaid/`](unsaid/README.md) | Zero-dependency Python `3.9+` engine (`detector.py`, `voi.py`, `brief.py`, `ledger.py`, `channels.py`, `mcp_server.py`, `installer.py`, `pilot.py`, `cli.py`). |
| [`skills/`](skills/README.md) | Model-agnostic 13-line canonical skill ([`skills/unsaid/SKILL.md`](skills/unsaid/SKILL.md)). |
| [`integrations/`](integrations/README.md) | Drop-in [`integrations/AGENTS.md`](integrations/AGENTS.md) block and multi-host configuration matrix. |
| [`hooks/`](hooks/README.md) | Cross-host lifecycle hooks ([`antigravity_hook.py`](hooks/antigravity_hook.py), [`universal_hook.py`](hooks/universal_hook.py)). |
| [`plugins/`](plugins/README.md) | Native plugin manifests for Google Antigravity, Codex CLI, and Claude Code. |
| [`scripts/`](scripts/README.md) | Deterministic archive builder ([`build_dist.py`](scripts/build_dist.py)). |
| [`dist/`](dist/README.md) | Downloadable SHA-256-verified ZIP bundles (`unsaid-skill.zip`, `unsaid-plugin.zip`, `unsaid-agents-md.zip`). |
| [`pilot/`](pilot/README.md) | 12-task UX Pilot checklist ([`UX_PILOT_PROTOCOL.md`](pilot/UX_PILOT_PROTOCOL.md)) + simulated pilot report & logs. |
| [`eval/`](eval/README.md) | 60-case Tier 0 suite, 36-task academic dev set, 50-task 5-benchmark suite ([`literature_50.json`](eval/literature_50.json)), Repair/`MEMORY.md` eval, and raw transcripts. |
| [`tests/`](tests/README.md) | 29 offline unit & portability tests (`python3 -m unittest discover -s tests`). |
| [`.github/`](.github/INDEX.md) | GitHub Actions CI ([`ci.yml`](.github/workflows/ci.yml)) and [PR template](.github/PULL_REQUEST_TEMPLATE.md). |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to contribute, coding rules, evaluation criteria, and mandatory pre-PR checks. |
| [`PROCESS.md`](PROCESS.md) · [`CHANGELOG.md`](CHANGELOG.md) | Process milestone graph and full chronological changelog. |

---

## Contributing

Contributions are warmly welcomed. Unsaid optimizes for **first-principles architectural improvements** rather than brittle keyword patches:

1. **Zero dependencies & Python 3.9+ safety:** Stdlib only in `unsaid/` and `hooks/`, docstrings everywhere, no runtime `X | Y` unions.
2. **0-byte clear restraint:** Never raise clear-task false positives or break strict output formats (`code`, JSON, tables).
3. **Measurable evidence:** Skill/prompt changes must stay `<= 20` lines (synced between `SKILL.md` and `AGENTS.md`) and show `Update (+) > WrongFlip (-)` on paired benchmarks without cherry-picking.
4. **Full local verification:** Run `python3 -m unittest discover -s tests -v`, `python3 eval/runner_ollama.py --mode detector --tier1 off`, and `python3 scripts/build_dist.py && (cd dist && shasum -a 256 -c SHA256SUMS.txt)` before submitting.

See **[CONTRIBUTING.md](CONTRIBUTING.md)** for full criteria, workflow steps, and PR requirements.

---

## Citation & Lineage

```bibtex
@misc{unsaid2026,
  title  = {Unsaid: Decoupled Uncertainty Detection, Value-of-Information Triage, and Zero-Freeze Clarification for AI Assistants},
  author = {Unsaid Contributors},
  year   = {2026},
  url    = {https://github.com/detasar/unsaid}
}
```

- **Prior Work:** Evolved cleanly from architectural lessons in archived `IntentSift` ([`detasar/intent-sift`](https://github.com/detasar/intent-sift), `main` @ `e7b4818` and `v0.2.0-exp-archive` @ `c491754`).
- **License:** Distributed under the [MIT License](LICENSE).
