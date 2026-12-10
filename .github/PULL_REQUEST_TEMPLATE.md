## Summary

<!-- Briefly describe what problem this PR solves and why it is a principled/architectural improvement rather than a narrow patch. -->

## Area Changed

- [ ] Core engine / CLI / MCP / Installer (`unsaid/`, `hooks/`)
- [ ] Portable Skill / Host Rules (`skills/unsaid/SKILL.md`, `integrations/AGENTS.md`)
- [ ] Benchmarks / Evaluation / UX Pilot (`eval/`, `pilot/`)
- [ ] Documentation / Packaging / CI (`README.md`, `dist/`, `.github/`)

## Contribution Criteria Checklist

- [ ] **Python 3.9+ stdlib only** (`from __future__ import annotations`, zero external runtime deps, docstrings on all modules/classes/functions).
- [ ] **`0`-byte clear restraint & fail-open safety** preserved (no clear-task false-positive spikes; strict `low >= medium >= high` monotonicity).
- [ ] **Lean prompts:** `skills/unsaid/SKILL.md` remains `<= 20` lines and synced with `integrations/AGENTS.md` (if touched).
- [ ] **Privacy & security:** No secrets, tokens, `.sqlite3` files, or local paths committed; symlink safety preserved.
- [ ] **Verification run cleanly after final edit:**
  - [ ] `python3 -m unittest discover -s tests -v` (`0` failures)
  - [ ] `python3 eval/runner_ollama.py --mode detector --tier1 off` (`clear_false_positive_rate <= 0.05`, `monotonic == true`)
  - [ ] `python3 scripts/build_dist.py && (cd dist && shasum -a 256 -c SHA256SUMS.txt)` (`OK`)

## Evidence (Before / After)

<!-- Paste measured benchmark metrics, latency/timeout impact, or test output here. -->
