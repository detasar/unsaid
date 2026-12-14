# Unsaid 07 · Which choice is missing?

A good question can still miss the reason someone will reject a draft. A designer wondering whether to put the product or its price first may already have the answer in earlier approved cards.

**The clearest gain came from prior work.** On eight recurring creative tasks across four actors, seeing applicable examples raised first-pass fit from 16/64 to 47/64. Both directions were served without a question on 19/32 pairs. The assistant selected a collection by title before seeing its contents. All inputs were fictional. These numbers measure the evidence pilot, not the installable skill.

[Read the results](RESULTS.md) · [Inspect the methods](METHODS.md) · [Follow the study log](LOG.md)

| Experiment | Decision |
|---|---|
| Discovery without hints | The reference and new approach each served 76/128 owner tests. The short rule served 85/128. Keep the reference installation. |
| Changing the available evidence | No method identified both designated missing topics on any of the 32 difficult pairs. |
| Required rule or preference | Reclassification helped in two narrow families. A lower threshold gave a comparable alternative. |
| Approved prior work | The strongest result justifies a separate trial on recurring tasks. Ambiguous examples still need a check. |

## Try the prototype

The experimental [Unsaid Precedents skill](unsaid-precedents/SKILL.md) is independent of the installed policy. Use the folder `unsaid-precedents` as a skill, or read its instructions directly. The skill adds no account access, background watcher or personal storage. It cannot grant permission to look through someone's history.

For an offline demo from this directory in the repository, use Python 3.9 or later. The demo uses an isolated ledger and the actual Unsaid 0.5 router. It cannot send a message.

```sh
python3 -B demo.py
python3 -B demo.py --threshold high
python3 -B demo.py --contract
```

The first two runs route the same medium-impact editorial choice. One recommends a question. The other permits a reversible sample. For an application, [host.py](host.py) demonstrates how to select one allowed collection through host-provided model callbacks. [evidence.py](evidence.py) filters records locally before exposing titles or examples. Only a trusted host can provide authorization and scope. The optional [card interface](card.py) and [source check](source_check.py) handle reversible preference observations. Facts, permissions, side effects, user replies and external delivery remain subject to the host's normal controls.

## Recount without model access

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 -B recount.py
python3 -B test_study.py
```

The recount needs only this folder. The integration tests and demo also use the repository's existing runtime. The study contains no raw conversations. Counts can be recomputed from the codes. Independent regrading would require new generations.

| Evidence | Files |
|---|---|
| Main decisions | [Frozen plan](PROTOCOL.md), [tasks](tasks.json), [assignment](design.py), [interventions](decision.py), [rubrics](rubric.py), [decisions](decisions.csv), [artifacts](artifacts.csv) |
| Evidence swap | [Amendment](TRANSFER.md), [tasks](transfer.json), [results](transfer-results.csv), [usefulness audit](utility.csv) |
| Evidence classification | [Amendment](SOURCES.md), [triples](roles.json), [results](sources.csv) |
| Selecting prior work | [Amendment](HISTORY.md), [examples](history.json), [results](history-results.csv) |
| Diagnostics | [Language](language.csv), [skill tasks](smoke.json), [skill checks](skill-smoke.csv) |
| Integrity | [Original plan](FREEZE.sha256), [transfer](TRANSFER.sha256), [classification](SOURCES.sha256), [history](HISTORY.sha256), [skill](SKILL.sha256) |

**Status.** Study 07 is a research branch. It does not change the stable release, runtime or user settings. All suggestions to a user in these experiments were simulated.
