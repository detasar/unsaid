# What Was Left Unsaid?

**An AI-Assisted Study of When Clarification Changes the Work**

A working title for a future paper. This directory is the experimental record for Unsaid. The product is still being evaluated. There is no new manuscript or arXiv submission in this supplement.

| Version | Timestamp | Branch | Rollback |
| --- | --- | --- | --- |
| 0.4.0 experimental | 13 December 2026 | `codex/unsaid-0.4-study` | Keep the [0.2.0 snapshot](https://github.com/detasar/unsaid/tree/d8ffa5ee16312b64f7ebc3656ba18a37902107ef) with its matching policy and packages |

**Start with [the results](RESULTS.md).** The compact route raised the primary count of successful synthetic owner outcomes from 34 to 38 out of 78 on a new set. It also introduced five interruptions in 78 control turns. In 28 of 39 hidden tasks, there was no proposal for the router to evaluate. The exploratory results leave the central question open.

## Contents

| File | Purpose |
| --- | --- |
| [HISTORY.md](HISTORY.md) | Which older experiments led to the present question |
| [LAB-NOTES.md](LAB-NOTES.md) | Ordered design decisions, discarded candidates, negative findings and reading list |
| [DECISIONS.md](DECISIONS.md) | Decision graph, alternative explanations and measurement incidents |
| [METHODS.md](METHODS.md) | Units of analysis, outcomes and later manuscript checklist |
| [INSTRUMENTS.md](INSTRUMENTS.md) | Task construction, grading and limitations |
| [RESULTS.md](RESULTS.md) | Full interpretation, comparisons and counterevidence |
| [VERIFICATION.md](VERIFICATION.md) | Software tests, replay scope and file fingerprints |
| [NEXT-STUDY.md](NEXT-STUDY.md) | Proposed next experiment, remaining uncertainty and human-study questions |
| [synthetic-tasks.json](synthetic-tasks.json) | H, J, K and V stimuli, reference decisions and scoring material |
| [native-development.json](native-development.json) and [native-tasks.json](native-tasks.json) | Native integration probes and two further task families |
| [labels.json](labels.json) | Models, methods, judgments and first-turn codes |
| [preference-scores.csv](preference-scores.csv) | 1,248 coded owner and control outcomes, with second judgments where available |
| [evidence-scores.csv](evidence-scores.csv) | The same 1,248 outcomes reassessed with user information visible to the actor |
| [objective-scores.csv](objective-scores.csv) | 520 outcomes on 52 tasks including isolated sessions and the historical key |
| [route-scores.csv](route-scores.csv) | 1,096 submitted records across arms with all three threshold decisions |
| [native-scores.csv](native-scores.csv) | 45 native sessions, separating transport, follow-through and relevance |
| [recount.py](recount.py) | Offline counts and cross-table checks using Python 3.9+ |
| [SHA256SUMS.txt](SHA256SUMS.txt) | Digests of this supplement, excluding the digest file itself |

## Audit the record

From this directory, run the following commands.

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 -B recount.py
```

The rows overlap. A second assessment does not create another participant or another model delivery. Replaying three thresholds also does not create three new observations. Report the denominator of each task family and condition.

Only fictional stimuli and allowlisted experimental fields are included. There are no real user transcripts, account records or raw model session logs. A reader can recalculate the tables. Reproducing an original model response or independently regrading work that was not shared would require a new trial.

## For the next entry

Record the research question, rival explanations, version fingerprints, planned comparisons, task provenance and endpoint before looking at outcomes. Then add observed failures, deviations, exclusions, verification, decision and next question. Retain prior tables and name any new scoring procedure. A follow-up experiment should receive a new record and its own frozen inputs.
