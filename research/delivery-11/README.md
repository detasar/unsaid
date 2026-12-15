# Can they use it unchanged?

**Study 11 · Four models, 64 fictional orders, two intended uses per order.**

An ISO date can be valid and still put a meeting in the wrong month. The useful question is whether the assistant delivered the file that fits this recipient’s use. We tested that directly under prewritten conditions.

[Read the paper](report.pdf) · [Inspect the results](RESULTS.md) · [Methods](METHODS.md) · [Research notes](LOG.md) · [Human exercise](HUMAN.md)

| Policy | Passing uses /512 | Questions /256 |
| --- | ---: | ---: |
| No skill | 433 | 199 |
| Unsaid 0.2.0 | 436 | 196 |
| Focus candidate | 446 | 214 |
| Generic care | 414 | 191 |

The released skill gained three uses with three fewer contacts. The difference varied by model and did not persist across repetitions. Focus gained thirteen with fifteen more contacts. Removing one subjective family reduced that gain to five. **We have no reliable overall win and no participant acceptance result.** The default policy is unchanged.

## Explore

- Download [the interactive chart](https://raw.githubusercontent.com/detasar/unsaid/codex/unsaid-11-delivery/research/delivery-11/explore.html) and open the saved HTML locally. Choose a model or exclude the disputed event cards.
- Download [the blind review exercise](https://raw.githubusercontent.com/detasar/unsaid/codex/unsaid-11-delivery/research/delivery-11/review.zip), unzip it and open the HTML locally. Responses remain on your device. Read the [consent and evaluation notes](HUMAN.md) first.
- See the [prospective comparison](PLAN.md), [Luna execution check](LUNA-PLAN.md) and [stage handoff experiment](HANDOFF-PLAN.md). The two additional plans were recorded after seeing earlier outcomes.

## Reproduce the scores

Run these commands from this directory on Python 3.9+ with SQLite support. They use the standard library and the saved synthetic outputs. They make no provider calls.

```sh
python3 -B test_study.py
python3 -B recount.py
python3 -B secondary.py
python3 -B filecheck.py
```

Compare with [summary.json](summary.json) and [additional-results.json](additional-results.json). For the optional native JSON and subtitle pass, install jq and ffprobe separately and pass `--native` to filecheck.py. See [file-results.json](file-results.json). Verify the release with `shasum -a 256 -c SHA256SUMS.txt`. The initial hash list [FREEZE.sha256](FREEZE.sha256) applies to the files inside [registered.zip](registered.zip). The [journal](LOG.md) explains the single portability fix.

## Data guide

| Files | Purpose |
| --- | --- |
| [Jobs](cases.py), [instructions](design.py), [controls](controls.py) | Original orders, client needs, arm text references, schedules and reader checks |
| [Records](records.csv), [file bodies](artifacts.json) | Model, policy, phase, order, contact path, word count, votes and file identifiers for each use |
| [Consumers](receivers.py), [recount](recount.py) | Per-use checks, paired differences and family-level uncertainty |
| [Execution evidence](delivery-only.json), [isolation](isolation.py), [handoff](handoff.py) | Supplementary outputs, schedules and fixed decision replay |
| [Review builder](review.py), [report source](report.tex) | Standalone local review exercise and typesetting source |

A, L, T and G denote Astra, Luna, Terra and Hydrogen. B, S, F and P denote the four arms in table order. Votes are Luna then Terra. A dash pair denotes no contact. The supplied-note condition scores only one side. An unavailable record is marked missing. An uninformative contact cannot change a client's inputs.

[Back to the main project](https://github.com/detasar/unsaid) · [Previous study](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/README.md)
