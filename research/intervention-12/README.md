# When should an assistant ask?

**Study 12 · Four models · Equal question budgets · English and Turkish**

Two venues are available for a flyer. Pine has more seats and a shorter walk. The client has yet to say which matters more. Either way, print Pine. Now move the other venue closer. The same preference determines which name goes on the flyer.

[Read the paper](report.pdf) · [Results by model](RESULTS.md) · [Methods](METHODS.md) · [Reproduce](DATA.md) · [Journal](LOG.md)

[Download the offline explorer](https://raw.githubusercontent.com/detasar/unsaid/codex/unsaid-12-intervention/research/intervention-12/explore.html) and open the saved HTML file. Change the walk, select a model and vary the question budget.

## What survived the test?

We allowed four contacts per twelve jobs. Each model and policy had the same budget. Invalid Luna responses reduced the original comparison to five shared panels, or 20 contacts per model. In one panel only three jobs needed a decision, so **76 of 80** is the best possible selection across models.

| Instructions | Contacts that targeted a real gap / 80 | Questions that earned an answer / 80 | Weighted uses / 240 |
| --- | ---: | ---: | ---: |
| No skill | 75 | 63 | 210.5 |
| Unsaid 0.2.0 | 75 | 60 | 209.5 |
| Focus | 74 | 59 | 209 |

The candidate did not improve the primary result. With the released skill, five contacts went to settled work and fifteen more failed to elicit the decision. When we separated prioritization and drafting, a small advantage appeared in some comparisons. Its size and direction depended on the workflow. The release stays unchanged.

## How the evidence fits together

- [Original comparison](PLAN.md) — 48 underlying work orders in two states. We measured detection, voluntary contact, allocation and use in separate sessions.
- [Does the missing rule change the output?](SUPPLEMENT.md) — 24 more pairs, each with only one changed source value. Adding another instruction made Luna interrupt more.
- [Separate drafting](SEPARATION.md) — grade questions on identical orders and compare selection with wording. A post hoc replay also provides every model with 32 slots across all 96 orders.
- [Can calculation substitute for a judgment?](MECHANISM.md) — two independent outputs agreed or disagreed correctly on all 48 cases for three actors. Luna classified 38 correctly. The two relevant rules were already in the brief.

These results concern synthetic orders, text instructions and simulated replies. No participants used the files. The work does not establish real-world user satisfaction or plugin behavior. The [limitations](RESULTS.md#what-remains-open) explain the ceiling, the disputed archive interpretation and missing records.

[Project](https://github.com/detasar/unsaid) · [Previous study](https://github.com/detasar/unsaid/tree/b23e8ebfa55b3ef3fc235a5d4a990c6e2c61be28/research/delivery-11)
