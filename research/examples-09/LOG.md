# Research journal · 14–15 December 2026

## Process

```mermaid
flowchart TD
    A[Verify the preceding 250 files] --> B[Hide preference rules behind examples]
    B --> C[Collect priority, single and pair responses]
    C --> D[Choose new work after attributes cross]
    C --> E[Reverse order and remove verbal cues]
    B --> F[Give the exact skill a new generation task]
    F --> G[Write for a new item and score blind]
    F --> H[Compare a future-use check on other tasks]
    D --> I[Compare acceptance with simpler rivals]
    E --> I
    G --> I
    H --> I
    I --> J[Keep deployment unchanged and share an opt-in experiment]
```

## Changelog

| Order | Observation or decision | Response |
|---|---|---|
| 1 | A simulated user with a salient criterion could answer the previous priority question very well. | Give the new responder only earlier likes and dislikes. |
| 2 | Gemini 4 Neon proposed a cheaper single-example critique, a neutral exit and a new target. | Freeze the controlled comparison. Allow a brief comment everywhere. |
| 3 | A prebuilt pair cannot measure whether the model invents the right examples. | Freeze a separate trial using the actual skill text and free writing. |
| 4 | Some generated differences were close to interchangeable. | Ask Neon to challenge the mechanism. Freeze a second-item check on the remaining families. |
| 5 | Case folding discarded two typographic contrasts. | Preserve the original exclusions, compute bounds and retain case in the proposal helper and subsequent experiment. |
| 6 | A raw nonempty field contained only whitespace. | Use the frozen stripped value. The count was 37 usable priority replies for Luna. |
| 7 | The alternative prompt drew more votes and tied on transfer. | Retain the short prototype and the previous installation. |
| 8 | A shorter interaction for the sender may take longer for the reader. | Keep word counts separate and document the need for a human evaluation. |

## Run inventory

The collector verified 754 completed model batches, 3,410 masked input records, and no unclosed collection tickets. There were 91 Astra, 215 Luna, 357 Terra and 91 Hydrogen batches. Two advisory Neon calls are excluded. Reusing inputs reduces the number of calls relative to analytical rows. The counts include evaluation work.

| Stage | Batches | Records |
|---|---:|---:|
| Controlled responses and reversals | 80 | 640 |
| Controlled new-item decisions | 196 | 1,268 |
| Exact skill proposals | 16 | 64 |
| Reactions to generated samples | 64 | 192 |
| Free writing | 96 | 353 |
| Blinded verdicts | 186 | 470 |
| Further contrast proposals | 16 | 64 |
| Further comparison responses | 64 | 256 |
| Further new-item decisions | 36 | 103 |

## Research background

[Eliciting Human Preferences with Language Models](https://arxiv.org/abs/2310.11589) examines interactive task specification, including open questions and informative examples. [Users Mispredict Their Own Preferences for AI Writing Assistance](https://arxiv.org/abs/2601.04461) looks at the gap between stated priorities and choices in a different task. [Bayesian Preference Elicitation with Language Models](https://arxiv.org/abs/2403.05534) explores uncertainty in interactive preference learning. These papers informed the research question. We did not import their data or attribute their findings to this synthetic experiment.
