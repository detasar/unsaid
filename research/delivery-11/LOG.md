# Study journal · 15 December 2026

## Decisions in order

1. [Study 10](https://github.com/detasar/unsaid/tree/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10) found that a targeted question metric could reward mere repetition. We moved the primary endpoint to the delivered file.
2. Gemini 4 Neon Medium challenged the hidden-response rule, policy length and absence of actual recipients. We added two masked readers, a general-care arm, a supplied-need control and a local consent-based exercise. We retained a one-contact budget and did not adopt every proposed condition.
3. We wrote the main protocol and hashed the prompts, jobs and consumers before model collection. [registered.zip](registered.zip) preserves those exact inputs. Direct and generic reader probes were added during collection. The human exercise and sensitivity checks were developed separately.
4. Each arm ran in fresh text sessions. The dated plans document what the actors received. One Gemini control batch was rejected for an action-related or unrecognized step. The invocation stopped. Its result was never used or retried. Still-unsent repetitions were collected separately. Gemini 4 Hydrogen Medium completed all primary records.
5. After observing the Luna supplied-note results, we froze the [delivery-load comparison](LUNA-PLAN.md). After seeing the Luna main results, we froze the [handoff comparison](HANDOFF-PLAN.md). Both use new model calls on existing cases. Neither is a fresh holdout.
6. Independent code review challenged the event-card criterion. We added a family-exclusion analysis and a post-write check with additional native parsers. We kept the primary results intact.
7. A negative test containing two statements exposed a portability difference. Python 3.9 raised the SQLite warning exception rather than the database error class. The distributed replay also treats that warning as rejection. The frozen scorer and the updated scorer produced byte-identical primary and secondary summaries on the recorded outputs with Python 3.9.6, 3.11.15 and 3.13.9. No actor output changed. Twelve tests passed on each version.
8. We left the installed policy and release unchanged. No paid API fallback, human-subject result, external recipient contact or arXiv submission is part of this record.

## Workflow

```mermaid
flowchart TD
    A[Freeze files and two customer requirements] --> B[Choose a question or stay silent]
    B --> C{Is a reply justified by both readers?}
    C -->|Yes| D[Deliver once per customer reply]
    C -->|No| E[Reuse one file for both customers]
    D --> F[Read the exact files and score both needs]
    E --> F
    A --> G[Supply one need before contact]
    G --> H[Replay with different execution conditions]
    F --> I[Separate information and delivery gaps]
    H --> I
    I --> J[Check family sensitivity and uncertainty]
    J --> K[Keep the release unchanged]
    K --> L[Invite independent opt-in review in a separate study]
```

## Accounting

| Part | Completed records |
| --- | ---: |
| Contact decisions across all main phases | 1,776 |
| Two reader votes on 820 distinct questions | 1,640 |
| Reader calibration | 256 |
| File deliveries across all main phases | 2,726 |
| Extra delivery-load files | 384 |
| Extra handoff files | 412 |

The underlying primary comparison involved 1,024 contact decisions and 1,776 deliveries for 2,048 scored uses. The other observations include controls, repeats and diagnostic work. There were 409 completed batches out of 410 in the core collection, plus 146 completed diagnostic calls. These counts exclude design consultation. Throughput depends on batch size and parallelism. The medians below are seconds per completed provider batch, not a person’s wait time.

| Actor | Contact | Delivery |
| --- | ---: | ---: |
| GPT-6.3 Astra | 11.34 | 15.62 |
| GPT-6 Luna | 14.93 | 16.80 |
| GPT-6.1 Terra | 10.02 | 13.94 |
| Gemini 4 Hydrogen Medium | 21.49 | 25.33 |

[Operations](operations.json) contains batch counts and reader controls. Coded records omit all raw questions. Readers cannot independently re-adjudicate those questions from the export. Files with identical bytes share a content identifier. Coded records preserve each separate use. No real client files, participant records, personal settings, machine paths, provider logs or credentials are included.
