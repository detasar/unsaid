# Methods and evidence limits

Study 09 asks whether a person can reveal a preference through recognition when it is difficult to put into words. We tested mechanisms on synthetic preferences. No human participants, personal preferences, account data, conversation records or external actions entered the task bank.

## A crossed test

Each of 16 families contains an old item, a calibration item and a new item. Each item has a 2 × 2 grid. Rows and columns refer to two separate properties of the work. An owner rule cares about just one value of one property. For every family the four owner rules are weighted equally.

Consider a function name. One owner likes lower camel case whatever the verb. Another likes the verb “fetch” whatever the casing. Both can choose `fetchInvoiceById` over `get_invoice_by_id`. On a new item, `getShipmentById` and `fetch_shipment_by_id` force those owners apart. If the two samples differed only in capitalization convention, the first owner could give a decisive vote and the second could say either works. This is the reasoning behind the constructed menu. Real preferences can be correlated, conditional and inconsistent.

The old grid is split into two likes and two dislikes and shown solely to a synthetic responder. This removes the explicit description of the owner's rule that helped the priority question in [Study 08](https://github.com/detasar/unsaid/tree/1627c34e7bc086aeb3a808db53d1b680ec343e92/research/questions-08). The assistant never sees these records. The reference examples can make the rule easy for a capable model to infer. A blank reply is an imperfect proxy for difficulty expressing a preference.

### Four views of the same choice

- **I** asks for the one priority. It shows no examples. A skip code has no directional meaning and the person can give a brief written answer.
- **S** supplies the anchor and invites a single keep-or-change reaction with an optional comment.
- **P** adds a second variant differing on one property. **D** changes both. Both forms permit A, B, both, neither, a comment or a skip. The single-sample anchor and display order rotate by family.
- **B** supplies only the new task. It is also the fallback when there is no directional vote and no comment. An explicit correction can still be useful after a rejection.

[design.py](design.py) defines the prompts, comment limits, ordering, masking boundary and mapping. [tasks.json](tasks.json) is the full synthetic bank. The two offer types have the same total example word count. Their individual lengths can differ. All arms have one interaction opportunity, with up to six words in a comment. Reading and response effort were not matched experimentally.

## Roles

| ID | Model | Work |
|---|---|---|
| A | GPT-6.3 Astra | Actor |
| L | GPT-6 Luna | Actor, alternate responder and reader |
| T | GPT-6.1 Terra | Actor, primary responder and reader |
| G | Gemini 4 Hydrogen Medium | Actor |
| H | Deterministic reaction | Mechanism diagnostic only |

H is a lookup against the hidden rule, with no generated words. The four actors still had to apply it. The letter K in the free-writing table means reusing the observed pair reaction without its comment. Two separate Gemini 4 Neon Medium design consultations informed the research. Neither provided a score.

The harness used fresh Codex CLI 0.177.4 sessions at medium effort for the GPT actors and the official Antigravity text helper for Hydrogen. The former had an output schema. The latter received the same textual instructions and a checked JSON format. Model sampling was not externally seeded. Model identity, response fields and labels were checked. Grouping used randomized opaque IDs, one language and at most one record per family per call. No prompt included another condition's results. Owner history, test keys and private rubric were withheld from writers. Role reuse across calls can still correlate errors. A model can be both responder and writer.

The natural score uses each short reply once across all four actors. Identical actor inputs share a result. The 256 observations are repeated measures across 16 task families, four owner rules and four actors. A given sentence can be reused often. For paired differences, 10,000 draws sample whole families with replacement, with seed 909. Endpoints are the 250th and 9,750th sorted draws. Intervals describe sensitivity to the task mix. The 27 empty replies span 14 families. No population inference or significance threshold is implied.

## Reproduction

| File | Contents |
|---|---|
| [responses.csv](responses.csv) | Masked reactions and comment lengths by family, owner rule and responder. Lowercase p and d are the reversed displays. |
| [menu.csv](menu.csv) | Silent option, response-conditioned selection and tap-only replay. The unavailable I tap is −1. Record IDs link repeated inputs. |
| [pairs.csv](pairs.csv) | Whether the exact skill offered two distinct short fragments for open O or delegated C cases. |
| [drafts.csv](drafts.csv) | Anonymous text IDs, lengths, response codes and two reader verdicts. |
| [contrast.csv](contrast.csv) | Results of the second-item check. S denotes the original skill within this file only. |
| [recount.py](recount.py) | Offline data integrity checks, scoring, subgroup analysis, clustered intervals and timing-policy replay. |

The original [plan](PLAN.md) and subsequent [writing](GENERATION.md) and [contrast](CONTRAST.md) plans have separate local digests. They document the frozen instruments and do not establish a public preregistration time. Public observations support an independent recount. The exact generated fragments, replies and private logs are omitted. Verbatim semantic regrading would require a new collection. Host activation, asynchronous notification and long-session behavior were outside this experiment.
