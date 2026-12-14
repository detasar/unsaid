# Unsaid research

[Home](../README.md) · [Release evidence](#release-evidence) · [Study guide](#study-guide) · [Reproduction](#reproduce-study-10)

## What makes a good answer unusable?

A museum asks for a presentation. Its trustees will vote after the talk. A second museum wants the same material to play unattended between talks. The first brief may depend on the motion up for a vote. The second may depend on how long each visitor stays. Neither answer follows from the word *presentation*.

**Study 10** asks whether a model can find that difference before showing examples. The practical idea is to identify the next use, consider a second plausible use and check whether the same work would survive both. Look for existing evidence before deciding to contact anyone.

[Read the six-page report](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/report.pdf) · [Browse the experiment](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10) · [Download the offline explorer](https://raw.githubusercontent.com/detasar/unsaid/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/explore.html)

### What we measured

Four models handled 64 original English and Turkish jobs across 16 areas. Each job had two different uses. In the separate planning task a pair counted only if the model named the relevant missing decision for **both** uses. Each column below covers 256 model–job pairs.

| Task | Common instruction | Unsaid 0.5 | Focus |
| --- | ---: | ---: | ---: |
| Identify the decision in a separate planning step | 184 | 195 | 197 |
| Ask for the decision, using the stricter scoring method | 16 | 23 | 30 |

These are separate experiments with different evaluation errors. The planning difference between Focus and 0.5 was **+0.78 percentage points**. Its resampled interval ran from −4.30 to +5.86 points. The data leave room for both benefit and harm.

The original question scorer credited **91 of 128** generic repetitions. The stricter method credited zero of those repetitions and missed **31 of 128** direct target questions. Neither score by itself establishes whether a person would accept the result. [See model-level scores and controls](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/RESULTS.md).

A separate [analysis of public human ratings](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/HUMAN.md) examined 89,867 criterion ratings from [CoVal](https://openai.com/safety-alignment/coval/). Learning a disputed preference did not reliably improve prediction of held-out first choices. Those participants never used Unsaid.

**Decision** · Keep Focus opt-in. The main downloads still contain experimental 0.2.0. Study 10 compares against the 0.5 research instructions. The report is a technical note. It has no peer review or arXiv submission.

## Study guide

The questions changed over time. Each link opens its preserved evidence. Scores from different protocols are unsuitable for a single progress chart.

| Record | Research question |
| --- | --- |
| [10 · Priorities](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10) | Can a model identify the deciding difference before offering examples? |
| [09 · Examples](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/examples-09) | Can two small previews help someone express a preference? |
| [08 · Questions](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/questions-08) | Which single answer would change the work most? |
| [07 · Discovery](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/discovery-07) | Can the assistant find relevant prior work without being given the clue? |
| [06 · Acceptance](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/acceptance-06) | Which missing detail changes whether a draft fits? |
| [0.5 · Silent decisions](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/v0.5.0) | What explains the 28 missed decisions? |
| [0.4 · Alternatives](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research) | When do plausible uses lead to incompatible outcomes? |
| [Early designs and 0.3](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/HISTORY.md) | How did the problem evolve from action detection to user intent? |

## Reproduce Study 10

1. Start with the [methods](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/METHODS.md) and [decision log](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/LOG.md). Check where additional controls entered the analysis.
2. Open the [pinned study folder](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10). Follow its offline instructions from that revision. The notebook includes checksums, coded observations and the report source. Recounting the records makes no live model calls.
3. To explore the candidate separately, inspect the [skill text](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/unsaid-focus/SKILL.md) or download the [Focus skill ZIP](https://raw.githubusercontent.com/detasar/unsaid/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/unsaid-focus.zip). Copy the extracted folder to a supported skills directory and invoke `$unsaid-focus`. The planning experiment used a separate [instrument](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/detect.py). Installing the skill alone does not reproduce that intervention.

The next test should measure whether people can use the delivered work unchanged, with consent and a fixed budget for interruptions.

## Release evidence

- **0.2.0** · [Diagnostics](../eval/results/UNSAID_020_DIAGNOSTICS.md), [protocol](../eval/results/unsaid-020-protocol.md), [preprint](../eval/results/unsaid-020.pdf) and [chart](../eval/results/unsaid-020-chart.png). These results belong to the release study.
- **Earlier work** · [50 literature tasks](../eval/results/LITERATURE_50_V2_REPORT.md), [critic calibration](../eval/results/LOCAL_CRITIC_ACADEMIC_REPORT.md), [repair](../eval/results/REPAIR_MEMORY_V2_REPORT.md) and [the evidence index](../eval/results/README.md).
- **UX pilot** · [Simulation](../pilot/SIMULATED_UX_PILOT_REPORT.md) and [proposed human protocol](../pilot/UX_PILOT_PROTOCOL.md). The simulation used artificial users.
- **Lineage** · [Changelog](../CHANGELOG.md) and [release process](../PROCESS.md). IntentSift is the deprecated predecessor.

[Return to the installable packages →](../README.md#choose-a-download)
