# Contributing to Unsaid

Contributions to **Unsaid** are welcome — especially principled improvements that raise human-AI alignment, cut unnecessary interruptions, or catch consequential ambiguities without breaking strict output formats.

---

## Core Design Philosophy

We prioritize **mental-model and architectural improvements** over brittle patches:
- **Prefer first-principles fixes over narrow keyword rules.** If a model misses an uncertainty or gives wrong advice, diagnose whether it is a structural signal failure (`unsaid/`), a context/brief boundary (`brief.py`), or a skill framing ambiguity (`SKILL.md`).
- **Keep instructions lean.** Every line added to `skills/unsaid/SKILL.md` or `integrations/AGENTS.md` consumes model attention across every conversation. Remove fluff before adding rules.
- **Report negative findings honestly.** Do not cherry-pick benchmarks, hide regressions (`WrongFlip`), or omit clear-task false positives.

---

## Coding & Repository Standards

1. **Zero external runtime dependencies:** Core code under `unsaid/` and `hooks/` MUST use **Python 3.9+ standard library only**.
2. **Python 3.9 syntax safety:** Use `from __future__ import annotations` and standard `typing` generics (`Optional[...]`, `Dict[...]`, `Tuple[...]`, `Union[...]`). Never use runtime `X | Y` union syntax in `isinstance()` or annotations executed at runtime in 3.9.
3. **Docstrings everywhere:** Every Python module, class, and function MUST carry a concise docstring.
4. **Folder indexes:** Any new directory must include an index (`README.md` with `Version`, `Timestamp`, `Branch`, `Rollback`, and a contents table) — **except `.github/`**, where you must update [`.github/INDEX.md`](.github/INDEX.md) instead (never create `.github/README.md`, which overrides the root homepage on GitHub).
5. **Security & privacy hygiene:** Preserve `0o700` directory / `0o600` file permissions and `O_NOFOLLOW` / `islink()` refusal on `Ledger`, installer targets, and pilot logs. Never commit API keys, tokens, `.sqlite3` DBs, `.unsaid/`, or local user home paths.

---

## Acceptance Criteria by Area

### 1. Skill & Prompt Rules (`skills/unsaid/SKILL.md`, `integrations/AGENTS.md`)
- Keep `skills/unsaid/SKILL.md` **<= 20 lines**.
- Keep `skills/unsaid/SKILL.md` and `integrations/AGENTS.md` 100% synchronized.
- Before claiming model-level improvements, show paired A/B evaluation evidence demonstrating **`Update (+) > WrongFlip (-)`** with zero increase in clear-task **False-Friction** or format breakage (`code`, JSON, concise tables).

### 2. Core Engine, Hooks, Installer & MCP (`unsaid/`, `hooks/`)
- Maintain **`<15 ms`** offline Tier 0 latency and strict fail-open behavior on Tier 1 timeouts or offline backends.
- Maintain **0-byte hook injection** on clearly specified tasks (`PreInvocation` returns `{}`).
- Preserve **strict sensitivity monotonicity** (`low >= medium >= high` flagged uncertainties).
- Verify path portability across spaces and non-ASCII/Unicode directory names (e.g., Turkish characters) with corresponding unit tests in `tests/`.

### 3. Benchmarks & UX Pilot Data (`eval/`, `pilot/`)
- Include clear upstream licenses/provenance and verify **zero data leakage** into held-out `eval/literature_50.json`.
- Keep datasets balanced between `should_intervene=True` and valid `clear` (`should_intervene=False`) cases so recall gains cannot hide over-questioning.
- Explicitly label AI-simulated user experiments (`pilot/simulated_*`) vs real human trials.

---

## Mandatory Pre-PR Verification

Run every check below cleanly from the repository root before opening a Pull Request:

```sh
# 1. All offline unit, installer, hook, MCP, and portability tests (29+ tests, 0 failures)
python3 -m unittest discover -s tests -v

# 2. Tier 0 bilingual 60-case rubric (<=5% clear FP, >=90% recall, strict monotonicity)
python3 eval/runner_ollama.py --mode detector --tier1 off

# 3. Deterministic release bundles & exact SHA-256 checksums
python3 scripts/build_dist.py && (cd dist/v0.4.0 && shasum -a 256 -c SHA256SUMS.txt)
```

---

## How to Submit a Pull Request

1. Fork [`detasar/unsaid`](https://github.com/detasar/unsaid) and create a focused branch from `main` (`git checkout -b fix/your-topic`).
2. Make focused, well-documented changes adhering to the criteria above.
3. Run all three verification commands above (`tests`, Tier 0 rubric, `build_dist` + checksums).
4. Open a Pull Request using [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md), sharing concrete before/after metrics or transcripts.

For the 0.4.0 experimental candidate, keep contextual observations separate from diagnostic detection. The host privately compares finished outputs for the same brief and reports the basis alongside unresolved facts, preferences and permissions. `unsaid_route` uses the existing phase policy without a model call or writes. Preserve diagnostic and hook contracts. Offline tests establish routing behavior, not model-level alignment gains.

The default build location is `dist/v0.4.0/`. Pass an explicit output directory to preserve other releases. During release preparation use a temporary output directory. Build the reviewed candidate into the versioned directory and verify its checksums before distribution. Never overwrite legacy archives. ZIP_STORED and fixed metadata avoid Python/zlib compression drift.
