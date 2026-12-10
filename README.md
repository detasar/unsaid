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
| [`eval/`](eval/README.md) | 60-case bilingual suite (`cases.json`), 36-task academic benchmark, Repair/`MEMORY.md` eval, and live Gemini/Ollama reports. |
| [`tests/`](tests/README.md) | Offline unit & portability tests (`python3 -m unittest discover -s tests`, 26 tests passing). |

## Status & History

- **Current branch (`unsaid`):** `v0.1.0` core, cross-host installer, deterministic ZIP archives (`dist/`), and Live Human UX Pilot kit complete. Latest live `Gemini Pro` benchmarks: `15/16` Skill / `14/16` Plugin on `pro16` v2 (`5/6` 0-byte clear restraint, `4/4` `clarifycode`), and `3/3` cross-session `.unsaid/MEMORY.md` retention + `3/3` false-premise resistance + `2/3` clean Turn-2 repair (`REPAIR_MEMORY_V2_REPORT.md`). Offline unit suite: `26/26` passing. Next: Live Human UX Pilot before public GitHub release.
- **Lineage:** Built from lessons learned in archived `IntentSift` (`main` @ `e7b4818` and `v0.2.0-exp-archive` @ `c491754`).
