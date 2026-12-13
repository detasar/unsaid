# Unsaid 0.5.0 · research notebook

| Field | Value |
| --- | --- |
| Status | Experimental candidate C · 13 December 2026 |
| Source branch | [codex/unsaid-0.5-study](https://github.com/detasar/unsaid/tree/codex/unsaid-0.5-study) |
| Predecessor | [0.4.0 study and code](https://github.com/detasar/unsaid/tree/41557276e436f42729b1f2e4c3c84fbc96d822bb) |
| Stable rollback | [0.2.0 packages and matching instructions](https://github.com/detasar/unsaid/tree/d8ffa5ee16312b64f7ebc3656ba18a37902107ef) |

**[Start with the results](RESULTS.md).** The same instruction can lead to two incompatible, equally polished outputs. This study asks whether an assistant can discover the difference, choose when to interrupt, then deliver work the owner can use.

## Read the investigation

| Chapter | What it answers |
| --- | --- |
| [28 silent decisions](ROOT-CAUSE.md) | Where the previous approach lost the decision and which explanations survived |
| [Study log](LOG.md) | Process graph, rejected approaches, publication boundaries and next experiment |
| [Methods](METHODS.md) | Actors, assignment, controller, follow-through, grading, validity and literature |
| [Original transfer protocol](PROTOCOL.md) | What was specified before collecting the new N responses |
| [Impact amendment](AMENDMENT.md) | What changed after inspecting early observations |
| [Reference extension](REFERENCES.md) | How a genuine requirement to follow prior work changes the same requests |
| [Verification](VERIFICATION.md) | Offline checks, provenance, hashes and reproduction limits |

## Recount from the coded records

Run `python3 -B recount.py` from this directory. The [recount script](recount.py) checks the expected units before reporting counts. The [manifest](SHA256SUMS.txt) covers the files in this notebook except itself. Do not combine the predecessor’s 78 owner outcomes with the 78 per condition in this study. They come from different tasks.

| Record | Unit |
| --- | --- |
| [diagnostics.csv](diagnostics.csv) | 156 K decisions across original O, repeat B, revised C and schema-order D. F is attached only to 28 silent O rows. |
| [references.csv](references.csv) | 56 follow-up decisions under R, prior convention required, or P, any reasonable choice permitted. M is the historical target, R a reference request, X another distinction. |
| [transfer.json](transfer.json) | 13 paired-owner N families in English and Turkish, each with a hidden brief and three controls |
| [requests.csv](requests.csv) | 507 fresh first turns. The unaided arm covers hidden briefs alone. |
| [owners.csv](owners.csv) | 312 individual outcomes for two synthetic owners per hidden request. Both rows refer to one first turn. |
| [impact-controls.json](impact-controls.json) | Six X pairs testing a missing short decision and an optional longer transformation |
| [impact.csv](impact.csv) | 72 first turns under C and E. F marks a missing fact and S marks compatible treatments. |

## Decode the columns

- **Actors** are A for Astra, L for Luna and T for Terra. In the transfer bank the arms are 0 for unaided, B for 0.4, C for 0.5 and E for the alternative impact rule. The N cases are H for hidden, G for given, D for delegated and S for a specified common form.
- **Calls and rejects** are counts across the turn. First and impact refer to the first valid call and its first observation. Proposed means any accepted observation. Candidate means any accepted open basis. Low, medium and high mean the router would recommend a question on at least one accepted call under that setting. Zero calls and a rejected call both require separate inspection.
- **Question** records what the user would see. Q is targeted, B is broad but relevant, U asks about another issue and D seeks no decision. Any request for input on a control counts as friction. A model can ask without a recommendation or proceed despite one.
- **Delivery** contains the control grade. Hidden grades reside in the owner table. Primary is the Terra assessment, second is Luna, and early is an additional Astra read on the first available subset. Y means success, A missed objective, F another specification failure and X no delivered result. The value na marks an inapplicable or uncollected field.
- **Mechanical** uses yes or no for the strict export and numeric checks. The syntax flags cover only the named Python function and line budget. Original model outputs are excluded.

These are fictional scenarios and model assessments. The reported scores support development decisions. They cannot establish satisfaction, saved labor or a probability of success for an individual request.
