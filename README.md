# Unsaid

**Catch what was left unsaid — without freezing your flow or burying you in questions.**

Unsaid (`v0.1.0`) is a zero-dependency Python (`3.9+`) skill, cross-host hook suite, and Model Context Protocol (MCP) plugin for AI coding and reasoning assistants. It separates **uncertainty detection** from the acting model, prices interruptions with **Value of Information (VoI)**, remembers settled context in a private **Intent Ledger**, and routes critical mid-flight choices through **non-blocking 1-tap channels** (macOS desktop watch or Telegram Inline Keyboards).

---

## Why Unsaid Exists

Prompt-only clarification rules hit a ceiling on modern frontier models: asking the acting model to police its own blindspots either causes confirmation bias or bloats prompts until strict output formats break.

Unsaid fixes this structurally:
1. **Decoupled "Second Eye" Detector (`unsaid/detector.py`):**
   - **Tier 0 (<15 ms, offline):** Deterministic bilingual (TR/EN) checks for destructive/irreversible scope, conflicting constraints, dangling referents, settled-ledger contradictions, and communication-repair cues.
   - **Tier 1 (Pluggable Counterfactual Critic):** Optional fast local Ollama (`qwen3:8b`, `gemma4:12b`, etc.) or OpenAI-compatible critic that checks whether two plausible interpretations change the deliverable — failing open safely if offline.
   - **Zero-byte restraint:** When a request is clear, hooks inject **0 bytes**.
2. **Value-of-Information Triage (`unsaid/voi.py`):**
   - Maps each uncertainty into `resolve_quietly` (context/workspace/research), `assume_with_receipt` (reversible smart default + 1-line note), `ask_focused`, or `gate_action` (irreversible guard).
   - Tunable `sensitivity` (`low`, `medium`, `high`), `strategy` (`practical`, `detailed`, `research`), and per-impact `ownership`.
3. **Zero-Freeze Async Channels (`unsaid/channels.py`):**
   - Independent work proceeds immediately while a high-impact choice waits in `unsaid watch` (macOS notification + 1-key reply) or Telegram 1-tap Inline Keyboards.
   - `PreInvocation` / `PostToolUse` hooks inject the user's answer into the active turn the moment it arrives.
4. **Shared Mental Model (`unsaid/ledger.py`):**
   - Privacy-hardened SQLite (`0700`/`0600`, `O_NOFOLLOW`) tracking settled decisions, reversible assumptions, and learned preferences across sessions.

---

## Quick Start

```sh
git clone https://github.com/detasar/unsaid.git && cd unsaid
python3 -m unittest discover -s tests
```

Or download pre-built SHA-256-verified archives directly from [`dist/`](dist/README.md):
- [`unsaid-skill.zip`](https://github.com/detasar/unsaid/raw/main/dist/unsaid-skill.zip) (standalone skill)
- [`unsaid-plugin.zip`](https://github.com/detasar/unsaid/raw/main/dist/unsaid-plugin.zip) (full plugin + hooks + CLI + MCP server)
- [`unsaid-agents-md.zip`](https://github.com/detasar/unsaid/raw/main/dist/unsaid-agents-md.zip) (`AGENTS.md` drop-in kit)
- [`SHA256SUMS.txt`](https://github.com/detasar/unsaid/raw/main/dist/SHA256SUMS.txt)

### 1. Standalone Portable Skill (Gemini, ChatGPT, Claude, Grok, Ollama)
Copy [`skills/unsaid/SKILL.md`](skills/unsaid/SKILL.md) into your host's skill directory or system prompt.

### 2. Local CLI & Preferences
```sh
python3 -m unsaid setup --sensitivity medium --strategy practical
python3 -m unsaid analyze "Clean up old records and deploy the app."
python3 -m unsaid watch --loop
```

### 3. One-Command Cross-Host Installer (`antigravity`, `codex`, `claude`, `agents-md`, `ollama`)
```sh
python3 -m unsaid install --host antigravity --dry-run
python3 -m unsaid install --host antigravity
python3 -m unsaid install --host codex
python3 -m unsaid install --host claude
python3 -m unsaid install --host agents-md
python3 -m unsaid install --host ollama
```
Inspect or remove any host installation cleanly:
```sh
python3 -m unsaid status --host antigravity
python3 -m unsaid uninstall --host antigravity
```

### 4. Downloadable Reproducible Archives (`dist/`)
- [`dist/unsaid-skill.zip`](dist/unsaid-skill.zip): Standalone portable skill bundle (`unsaid/SKILL.md`, `unsaid/README.md`, `unsaid/LICENSE`).
- [`dist/unsaid-plugin.zip`](dist/unsaid-plugin.zip): Complete cross-host plugin bundle (`unsaid/`, `hooks/`, `plugins/`, `skills/`, `integrations/`).
- [`dist/unsaid-agents-md.zip`](dist/unsaid-agents-md.zip): Repository-wide instruction kit (`AGENTS.md`, `SKILL.md`, `LICENSE`).
- Verify digests with `(cd dist && shasum -a 256 -c SHA256SUMS.txt)` or rebuild via `python3 scripts/build_dist.py`.

### 5. Optional 1-Tap Telegram Relay
```sh
export UNSAID_TELEGRAM_TOKEN="123456:your-bot-token"
python3 -m unsaid telegram --chat-id YOUR_CHAT_ID --sender-id YOUR_USER_ID --loop
```

### 6. Live Human UX Pilot (`pilot/`)
Follow [`pilot/UX_PILOT_PROTOCOL.md`](pilot/UX_PILOT_PROTOCOL.md) and log real daily tasks:
```sh
python3 -m unsaid pilot log --task-id P04 --task "Metric scope check" --category ambiguous --arm plugin --rating hit --questions 1 --saved-rework yes
python3 -m unsaid pilot report
```

---

## Repository Index

| Path | Description |
| :--- | :--- |
| [`unsaid/`](unsaid/README.md) | Zero-dependency Python 3.9+ core engine, VoI triage, SQLite ledger + `MEMORY.md`, channels, MCP server, cross-host installer, pilot logger, and CLI. |
| [`skills/`](skills/README.md) | Model-agnostic <20-line `unsaid` skill (`skills/unsaid/SKILL.md`). |
| [`integrations/`](integrations/README.md) | Cross-host templates including fenced `integrations/AGENTS.md` and setup matrix. |
| [`hooks/`](hooks/README.md) | Cross-host lifecycle hooks (`antigravity_hook.py`, `universal_hook.py`). |
| [`plugins/`](plugins/README.md) | Host-native plugin bundles for Antigravity and Codex/Claude. |
| [`scripts/`](scripts/README.md) | Deterministic release archive builder (`scripts/build_dist.py`). |
| [`dist/`](dist/README.md) | Downloadable SHA-256-verified archives (`unsaid-skill.zip`, `unsaid-plugin.zip`, `unsaid-agents-md.zip`). |
| [`pilot/`](pilot/README.md) | 12-task Live Human UX Pilot protocol and Go/No-Go checklist (`pilot/UX_PILOT_PROTOCOL.md`). |
| [`eval/`](eval/README.md) | 60-case bilingual suite (`cases.json`), 36-task academic dev set, held-out 50-task 5-benchmark suite (`literature_50.json`), Repair/`MEMORY.md` eval, and live Gemini/Ollama reports. |
| [`tests/`](tests/README.md) | Offline unit & portability tests (`python3 -m unittest discover -s tests`, 29 tests passing). |
| [`.github/`](.github/README.md) | GitHub Actions CI (`workflows/ci.yml`) testing Python 3.9, 3.11, 3.13 + deterministic `dist/` checksums. |

## Verified Scientific Evidence (50-Task Held-Out 5-Benchmark Suite)

Blind randomized 3-way evaluation on `Gemini Pro` across **50 zero-leakage peer-reviewed tasks** (`ClarifyCodeBench`, `CLAMBER`, `AskBench`, `FalseQA`, `AmbigQA` — see [`LITERATURE_50_V2_REPORT.md`](eval/results/LITERATURE_50_V2_REPORT.md)):

| Arm | Adequate Outcomes (Wilson 95% CI) | Update (+) / WrongFlip (-) | Exact McNemar `p` | Intervention Recall | False-Friction | Precision / F1 |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Baseline | 28/50 (56.0%, [42.3%, 68.8%]) | — | — | 16/32 (50.0%) | 2/18 (11.1%) | 88.9% / 0.640 |
| **Unsaid Skill** | **33/50 (66.0%)** | `6 / 1` | `0.1250` | 21/32 (65.6%) | 2/18 (11.1%) | 91.3% / 0.764 |
| **Unsaid Full Plugin** (`gpt-oss:20b` hook) | **36/50 (72.0%, [58.3%, 82.5%])** | **`9 / 1`** | **`0.0215`** | **22/32 (68.8%)** | **2/18 (11.1%)** | **91.7% / 0.786** |

In a companion 12-task **Simulated Human UX Pilot** ([`SIMULATED_UX_PILOT_REPORT.md`](pilot/SIMULATED_UX_PILOT_REPORT.md), AI busy-engineer persona simulation — not real human subjects), Unsaid Full Plugin scored **`10/12` (83.3%) Hit**, **`0/12` (0.0%) Annoying**, and **`4.58/5` usability** vs Baseline `5/12` (41.7%) Hit, `4/12` (33.3%) Annoying, and `3.08/5` usability.

## Status & History

- **Public Release (`v0.1.0`):** Published at [`https://github.com/detasar/unsaid`](https://github.com/detasar/unsaid) with CI (`workflows/ci.yml`), SHA-256-verified `dist/` archives, cross-host installers (`antigravity`, `codex`, `claude`, `agents-md`, `ollama`), and full experimental provenance (`eval/`, `pilot/`, `29/29` unit tests).
- **Lineage:** Built from lessons learned in archived `IntentSift` ([`detasar/intent-sift`](https://github.com/detasar/intent-sift), `main` @ `e7b4818` and `v0.2.0-exp-archive` @ `c491754`).
