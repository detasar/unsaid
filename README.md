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

### 3. Google Antigravity Plugin
Point your workspace/plugin config to [`plugins/antigravity/`](plugins/antigravity/plugin.json) (wires `PreInvocation`, `PreToolUse`, and the `unsaid` stdio MCP server).

### 4. Codex CLI / Claude Code Plugin
Use [`plugins/universal/`](plugins/universal/plugin.json) (`UserPromptSubmit`, `PostToolUse`, `PreToolUse`, and `mcp.json`).

### 5. Optional 1-Tap Telegram Relay
```sh
export UNSAID_TELEGRAM_TOKEN="123456:your-bot-token"
python3 -m unsaid telegram --chat-id YOUR_CHAT_ID --sender-id YOUR_USER_ID --loop
```

---

## Repository Index

| Path | Description |
| :--- | :--- |
| [`unsaid/`](unsaid/README.md) | Zero-dependency Python 3.9+ core engine, VoI triage, SQLite ledger, channels, MCP server, and CLI. |
| [`skills/`](skills/README.md) | Model-agnostic <30-line `unsaid` skill (`skills/unsaid/SKILL.md`). |
| [`hooks/`](hooks/README.md) | Cross-host lifecycle hooks (`antigravity_hook.py`, `universal_hook.py`). |
| [`plugins/`](plugins/README.md) | Host-native plugin bundles for Antigravity and Codex/Claude. |
| [`eval/`](eval/README.md) | 60-case bilingual benchmark (`cases.json`), rubric, and Ollama runner. |
| [`tests/`](tests/README.md) | Offline unit tests (`python3 -m unittest discover -s tests`). |

## Status & History

- **Current branch (`unsaid`):** Clean-slate `v0.1.0` architecture; offline unit suite and Tier 0 evaluation verified; live Gemini and on-prem Ollama A/B benchmarking in progress.
- **Lineage:** Built from lessons learned in archived `IntentSift` (`main` @ `e7b4818` and `v0.2.0-exp-archive` @ `c491754`).
