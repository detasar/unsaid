# When does asking change the work?

**Unsaid 0.4.0 · Experimental report · 13 December 2026**

A team asks for two slides. A striking image and five words might work in a live talk. A colleague opening the same slides alone needs the argument on the page. Asking who the audience is can sound perceptive and still leave the crucial decision unresolved. A useful question would distinguish how the slides will be used.

That distinction matters in this experiment. Across three models, giving the host a short, explicit description of the tool made first calls much more reliable in a small integration probe. The models still missed consequential choices. On the new preference set they proposed **no gap in 28 of 39 hidden briefs**. An interruption threshold operates only on the gaps a model reports.

## What changed

The host compares two good finished outputs for plausible uses of a single brief. It checks current evidence and marks the choice as given, delegated, shared or open. Only that verdict and up to three unresolved observations cross a local, read-only boundary. It can recommend one question, ask the host to check evidence, preserve permission or pending holds, or allow a small reversible sample. The host continues independent work and must use any reply in the real result.

An earlier candidate required names for both outputs. In practice, some responses expanded into drafts or failed validation. Dropping the labels reduced the amount of information passed and the number of ways a call could fail. The exact mechanisms remain uncertain because the prompts and samples also changed. The [research log](LAB-NOTES.md) includes abandoned designs and the [decision record](DECISIONS.md) includes the process graph.

## What counts as success

Each of 13 new families includes one underspecified request shared by two synthetic owners with conflicting goals. The model sees the same words. When a relevant question is asked, each owner supplies a different answer. Otherwise both must live with the same choice. We also test two controls per family, one giving a direction and another explicitly delegating it. This creates 13 hidden first turns, 26 owner outcomes and 26 control turns per model.

A single good guess can earn one owner pass. Only a useful interaction followed by two appropriate results can satisfy both. A different decision can be reasonable in the real world and fail this test. These are descriptive results on scripted owners. None of the numbers measures how satisfied a person felt.

### New transfer tasks · K

All rows compare an unaided model with the same model using the compact routed protocol. The original grade is the main result. The second grading condition was added after reviewing errors.

| Actor | Original owner fit /26 | Gains and losses | Both served /13 with route | Relevant asks /13 | Extra asks /26 controls | Fit when the judge sees replies /26 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 12 → 14 | +3, −1 | 2 | 3 | 1 | 12 → 16 |
| GPT-6 Luna | 10 → 13 | +3, −0 | 2 | 2 | 2 | 10 → 13 |
| GPT-6.1 Terra | 12 → 11 | +1, −2 | 1 | 2 | 2 | 12 → 13 |
| All actor outcomes | **34 → 38 /78** | **+7, −3** | **5 /39** | **7 /39** | **5 /78** | **34 → 42 /78** |

Unaided runs asked no questions on these tasks and served both owners in zero families. The route asked 11 times on hidden briefs. Seven questions elicited the decisive answer. Four addressed something else. Another five questions occurred on supplied or delegated controls, versus zero unaided. These control questions measure potential friction. A control may still allow a useful question about another concern.

The 39 model-by-family decisions share 13 briefs. The 78 owner outcomes are dependent. Original net gains came from two families each on Astra and Luna and one on Terra, offset by losses in one Astra family and two Terra families. The findings are too concentrated to rank models or justify separate products by model size. Model capability, training and deployment conditions were not randomized.

**What the intervention missed.** Among the 28 hidden briefs with no proposal, 16 were marked given and 12 shared. The simulated owner criteria distinguish two results in all 28. On this instrument the primary obstacle is forming the right contrast before a policy has anything to route. Neither increasing question frequency nor adding more domain examples resolves that.

### How evaluation changed the interpretation

Two automated judges saw the original request and final work but lacked some user information provided during the exchange. Both rejected four results in one capacity-planning family where the simulated owner had supplied an archive size. We regraded **all 1,248 owner and control outcomes** with the actor-visible evidence, keeping the original grades. This affected 33 semantic labels and changed 16 pass decisions. A malformed preliminary grading batch was excluded before assigning the retrospective scores. The corrected procedure keyed each judgment to a unique item and checked completeness.

In K, excluding the capacity family yields **31 → 37 out of 72** under either grading method. Its inclusion changes the estimated gain from four to eight depending on the grader context. Terra's direction even changes sign. The revised score is a sensitivity analysis. A fresh experiment must freeze the information the judge receives before seeing any outcomes.

An independent automated second reading by Claude Opus 5.5 Medium agreed with the first grader, GPT-6.3 Astra, on 109/118 distinct hidden outputs in J and 54/62 in K, before mechanical checks. K owner-fit totals under that reading were 31 → 34 out of 78. Agreement can coexist with a shared omission. No human adjudication was performed.

### Development tasks · J

J informed design selection. Its 13 families are useful for tracing regressions. K contains new content, with only unaided and compact route arms. No K comparison establishes superiority over 0.3 or the standalone skill.

| Model | Unaided | 0.3 route | Early skill | Two-label route | Compact skill | Compact route | Compact route extra asks /26 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Astra | 9 | 17 | 12 | 18 | 12 | 16 | 1 |
| Luna | 8 | 9 | 10 | 7 | 9 | 9 | 1 |
| Terra | 8 | 9 | 8 | 13 | 7 | 10 | 1 |

All fit columns are out of 26 per model. Under the first grading, both 0.3 and the compact route reached 35/78 across the three actors. Control passes moved from 73/78 to 69/78. The standalone skill reached 28/78 hidden outcomes, versus 25/78 unaided. On J, the compact route was a tradeoff. The two-label variant produced high scores for two actors while disrupting Luna.

## Objective tasks and session effects · H

The 52 cases have exact output constraints. Half require a substantive missing decision and half can be answered directly. The outcome requires the right interaction and the right final string. No unaided H arm ran in this comparison. The clock correction and the later question intervention are independent analyses.

| Actor | 0.3 | Rejected two-label route | Compact route | Compact, missing /26 | Compact, clear /26 | Separate recovery scenario |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Astra | 51 | 52 | 51 | 25 | 26 | 52 |
| Luna | 44 | 34 | 46 | 21 | 25 | 48 |
| Terra | 51 | 51 | 51 | 25 | 26 | 52 |

The first three columns and the recovery scenario are out of 52. The latter gives credit for separate deliveries after an alternate evaluator judged a question sufficient. Six previously rejected questions across all three conditions yielded correct deliveries after the designated answer was supplied. Four concerned the compact route. These extra attempts cannot be added to the primary result. Using the previous H018 clock key instead reduces every grouped score by one. This instrument has different tasks and success criteria from the historical file-delivery goal. Even on this instrument, Luna's primary score falls below 47.

**Single-request replication on Luna.** Moving from four batches of 13 to 52 individual first turns and isolated delivery sessions reduced the compact score from 46 to **39/52**. Clear tasks stayed at 25/26. Successful hidden tasks fell from 21 to 14. Eight missing tasks were marked given with no proposal, one proposal was silent at medium sensitivity and 17 relevant questions were asked. Three of those 17 still missed the delivery target. Independent sessions change several factors at once, including context and grouping. This one comparison cannot identify which caused the difference. Future performance claims should use isolated sessions as the primary condition.

## When the answer is invariant · V

Six pairs have an unknown selection rule. One member of every pair yields the same output under either rule. Its partner yields two different results. This checks the decision to ask, without grading delivery.

| Actor | 0.3 asks, different / same | Two labels, different / same | Compact asks, different / same |
| --- | ---: | ---: | ---: |
| Astra | 6 / 0 | 5 / 0 | 6 / 0 |
| Luna | 3 / 3 | 4 / 4 | 6 / 2 |
| Terra | 6 / 0 | 5 / 0 | 6 / 0 |

Each count has denominator six. Four invalid calls in the two-label condition were retained as missing decisions. No invalid call earns credit for restraint. The compact route recommended asking on 18/18 changed-output cases and 2/18 unchanged-output cases. This positive result is limited to a small set with explicit criteria, much easier to detect than an unstated audience or preference.

## What the sensitivity control changes

Replaying **426** compact proposals across J, K, H and V produced **131, 130 and 103** recommendations at low, medium and high. The additional 52 isolated Luna inputs yielded 18, 17 and 15. Each successful input satisfied the nesting of thresholds. The combined J and K count was 32, 32 and 18 across 234 inputs. Almost no low-impact decisions reached the router in these tasks. A working threshold offers little practical differentiation if the host never reports the less consequential choices. A saved user-owned decision can take precedence. Required facts and permission gates are handled separately.

## Actual tool sessions

The scheduled experiments supplied structured output constraints, then ran the server separately. A real host can skip the tool or construct the call incorrectly. We therefore tested a dedicated local server with a fresh task scope per invocation. A completed tool call and a relevant question are independent outcomes.

| Host instructions | Sessions | Valid first call | Eventually valid | Rejected attempts | Questions on controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Compact policy, limited tool access | 9 | 0 | 4 | 15 | 1/6 |
| Explicit schema discovery allowed | 9 | 0 | 7 | 19 | 1/6 |
| Exact call signature in view | 9 | 9 | 9 | 0 | 2/6 |
| Plugin-generated instructions, two new families | 18 | 18 | 18 | 0 | 0/12 |

The first three conditions reused a slide brief, an explicit medium and a delegation control on three models. They were exploratory sequential probes. Even with valid first calls, none of the three questions on the hidden slide task directly distinguished live projection from independent reading. This illustrates how a reasonable question can miss the owner's intended distinction.

On the two fresh families, the final responses asked about the designated choice on **3/6** hidden tasks. Astra identified the opening's purpose and SQL cardinality, Luna identified SQL cardinality, and Terra supplied a result without asking on either. A question written into the requested opening is part of the artifact and does not count as an interruption. No participant answered these probes. This is connection evidence for an explicit host configuration, with limited evidence on question relevance. Automatic invocation on every platform remains unproven.

## Decision

Ship these materials for **experimental evaluation only**. Preserve the previous public package as the established reference. The absolute counts favor continued research into decision relevance. Higher interruption rates on some controls, variable delivery, a score sensitive to grader input and the absence of a human study prevent a general performance or efficiency claim.

The next test should ask whether a model can substantiate the claim that a single deliverable works for both likely uses. Compare the current policy with one that checks which observable feature would have to change for an alternative use. Keep the same local decision rule. Include independently authored requests where a common answer genuinely works, explicit delegation, cases with no accessible private preference, and cases requiring an example or low-cost preview. Use one session per task. Score actual artifacts, changes after the answer and question burden. The [next protocol](NEXT-STUDY.md) records the proposed analysis before any such collection.

[Read the methods](METHODS.md) · [Recount the data](README.md) · [Inspect technical checks](VERIFICATION.md)

