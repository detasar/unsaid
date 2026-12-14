# Contributing to Unsaid

[Home](README.md) · [Examples](docs/examples.md) · [Research](research/README.md) · [Process](PROCESS.md)

Start with a failure someone would notice. Where did the assistant lose the user’s intent? It might have missed the deciding preference, asked despite sufficient evidence, lost a reply, or produced work that ignored the answer. A useful change explains the cause and applies across different tasks.

For a behavior change, include a small fictional reproduction and a clear control. Show what changed in the final result, how many interruptions it cost, and where the method still fails.

## Repository map

| If you are working on… | Start here |
| --- | --- |
| First use, settings and integrations | [docs](docs/README.md) |
| Assistant instructions | [skills](skills/README.md) and [AGENTS.md](integrations/README.md) |
| Detection, routing, profiles or replies | [Python runtime](unsaid/README.md) |
| Host wiring | [plugins](plugins/README.md) and [hooks](hooks/README.md) |
| Regression coverage | [tests](tests/README.md) and [CI](.github/INDEX.md) |
| Experimental design | [research](research/README.md), [evaluation](eval/README.md) and [pilot](pilot/README.md) |
| Reproducible downloads | [builder](scripts/README.md), [packages](dist/README.md) and [changelog](CHANGELOG.md) |

## Keep changes focused

- Use the Python 3.9+ standard library. Keep annotations compatible with 3.9 and document modules, classes and functions. Give a new directory a useful index. Use `.github/INDEX.md` inside the GitHub metadata folder to preserve the root homepage.
- Keep the shipped skill and AGENTS.md policy synchronized. Limit the main skill to 20 lines. Evaluate new wording separately. Show more beneficial corrections than wrong reversals, with no increase in unnecessary questions on clear requests or format violations.
- Preserve the short-request Tier 0 target of under 15 ms, fallback on unavailable critics, empty hook context on clear requests, sensitivity ordering and separate holds. Test paths with spaces and non-ASCII characters.
- Preserve private directory and file permissions (`0700` and `0600`) and symlink refusal for local state, installer targets and pilot logs. Exclude personal paths, secrets, conversations, local databases and `.unsaid/`.
- Preserve scored inputs and historical outputs. Record provenance and licenses. Keep held-out tasks separate. Include both clear and ambiguous cases, publish negative results and identify simulated users.

## Verify your change

From a clean checkout, use a POSIX shell. The following checks do not need any model access.

```sh
python3 -B -m unittest discover -s tests
python3 -B eval/runner_ollama.py --mode detector --tier1 off
tmp=$(mktemp -d)
out=$(cd "$tmp" && pwd -P)
python3 -B scripts/build_dist.py "$out"
diff -u dist/v0.2.0/SHA256SUMS.txt "$out/SHA256SUMS.txt"
(cd dist/v0.2.0 && shasum -a 256 -c SHA256SUMS.txt)
```

Check the bilingual rubric for at most 5% false alarms on clear tasks, at least 90% recall and `monotonic` equal to `true`. Record misses and changed costs. Build into a temporary directory to protect the published downloads.

## Submit

Create a focused branch from `main`. Open a pull request with [the checklist](.github/PULL_REQUEST_TEMPLATE.md), a concise explanation and reproducible evidence. Keep private materials out of reports. Flag intentional package changes for separate review against the [release process](PROCESS.md).
