# `dist/` — Downloadable Release Archives

- **Version:** `0.2.0`
- **Timestamp:** `2026-12-12`
- **Branch:** `unsaid`
- **Rollback:** `git checkout v0.2.0-exp-archive` or `git checkout main`

## Contents Index

| File | Purpose |
| :--- | :--- |
| `unsaid-skill.zip` | Portable skill package (`unsaid/SKILL.md`, `unsaid/README.md`, `unsaid/LICENSE`) for ChatGPT, Claude, Antigravity, Codex, and Grok. |
| `unsaid-plugin.zip` | Full cross-host plugin bundle (`unsaid/`, `hooks/`, `plugins/`, `skills/`, `integrations/`, `README.md`, `LICENSE`). |
| `unsaid-agents-md.zip` | Repository-level instruction kit (`AGENTS.md`, `SKILL.md`, `LICENSE`). |
| `SHA256SUMS.txt` | Reproducible SHA-256 digests (`cd dist && shasum -a 256 -c SHA256SUMS.txt`). |

## 0.2.0 experimental release

The default builder output is now [`v0.2.0/`](v0.2.0/README.md), containing all three ZIPs and SHA256SUMS.txt. `python3 scripts/build_dist.py /explicit/output` preserves an explicit destination. The existing parent archives and checksum file are historical Unsaid 0.1.0-era bytes and remain unchanged. Verify versioned downloads against their accompanying checksum file.
