# The missing decision has to reach the router

**We selected C for the 0.5.0 experimental build.** On 13 new synthetic requests with two possible owners and three actors, the primary automated reader accepted **38 of 78** outcomes with C and **30 of 78** with the 0.4 comparison. The unaided run scored **20 of 78**. Compared with 0.4, C asked one additional question on 117 controls. The numbers support a limited product experiment. They leave substantial room for improvement.

## The first question

A team wants one latency figure. The three observations are 12, 14 and 180 milliseconds. The median of 14 describes ordinary performance. A peak of 180 describes an incident. The right headline depends on what the meeting needs to decide. A short answer can be mathematically sound and still be the wrong deliverable.

We used identical hidden requests under two incompatible owner requirements. A relevant question unlocked the supplied direction for each owner separately. Direct answers were graded twice. A question about an unrelated issue unlocked no target information. Given, delegated and common-form variants measured when the assistant got in the way.

## Outcomes

| Condition | Target question | Other question | Owner fit | Both served | Control asks | Control delivery |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 · unaided | 0/39 | 0/39 | 20/78 | 0/39 | — | — |
| B · 0.4 | 9/39 | 2/39 | 30/78 | 9/39 | 2/117 | 102/117 |
| C · 0.5 selected | 16/39 | 2/39 | 38/78 | 15/39 | 3/117 | 104/117 |
| E · impact variant | 17/39 | 2/39 | 44/78 | 16/39 | 7/117 | 100/117 |

Each question denominator counts one interaction per family and actor. The owner denominator counts both possible recipients. One common first draft can satisfy one recipient by chance. Controls were run only with the plugin arms. An interruption in a progress update counts even if a delivery follows.

- **Matched comparison.** From B to C, 11 owner outcomes changed from fail to pass and three went the other way. The net difference was eight outcomes, or 10.3 percentage points. Six families improved, one declined and six were unchanged under the primary reading. The corresponding 95% descriptive percentile range from resampling the 13 whole families was +2 to +14 outcomes per 78. The small, editorially constructed bank does not support population-level confidence.
- **After a useful question.** C elicited a target decision on 16 of 39 interactions, seven more than B with no reversals on this measure. Among the corresponding 32 possible owner deliveries, the primary reader accepted 31. That conditional rate is highly selected. The main loss was earlier in the process. Of the 23 remaining interactions, two asked about something else and 21 asked nothing.
- **Alternative E.** E scored six more owner fits than C, with seven gains and one loss. Yet E asked on seven controls compared with three for C and yielded only one additional target question overall. The [recorded rule](AMENDMENT.md) rules out personal selection if interruptions rise. Delivery can also vary because of sampling. E had access to early development findings, so this arm is exploratory.
- **Different tasks, different evidence.** In the predecessor’s [own study](https://github.com/detasar/unsaid/blob/41557276e436f42729b1f2e4c3c84fbc96d822bb/research/RESULTS.md), a score of 38/78 came from other briefs. The 0.4 comparator here was run anew. Comparisons in this table are always within this bank.

## Where the models differed

| Actor | Unaided | B | C | E | Target asks B → C / 13 | Control asks B → C / 39 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 8/26 | 13/26 | 17/26 | 20/26 | 5 → 9 | 0 → 2 |
| GPT-6 Luna | 6/26 | 9/26 | 10/26 | 10/26 | 2 → 3 | 2 → 1 |
| GPT-6.1 Terra | 6/26 | 8/26 | 11/26 | 14/26 | 2 → 4 | 0 → 0 |

Astra showed the largest increase in target questions, alongside two new interruptions. Terra improved under C without a control interruption. Luna reported eight open decisions under C, compared with three under B, but only three of those eight led to a medium-threshold question. Lowering the threshold would have exposed all eight recommendations, including unverified targets. The data suggest a difference in how the actors classified consequences. One run per family cannot establish a capability ranking or support model-specific rules.

Luna’s C delivery count on the 39 controls increased from 26 to 32. Under E it fell to 27, with three control interruptions and three rejected tool attempts. A nonempty observation with no usable question or dependent action cannot be routed safely. All three rejections were on that actor in E. We retained the checks and counted the rejected attempts. These observations describe failure locations. They do not identify an intrinsic property of Luna or prove the cause of a prior release’s results.

## A lower threshold has a cost

| Arm | Valid route on request | Attempts | Rejected | No call | Open on hidden | Hidden recommendations L / M / H | Control recommendations L / M / H |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 132/156 | 132 | 0 | 24 | 12/39 | 12 / 11 / 7 | 2 / 2 / 1 |
| C | 150/156 | 157 | 0 | 6 | 29/39 | 29 / 18 / 7 | 17 / 5 / 4 |
| E | 150/156 | 159 | 3 | 6 | 23/39 | 23 / 20 / 7 | 19 / 9 / 2 |

These are replays at low, medium and high sensitivity with identical observations. The control denominator is 117 and the hidden denominator is 39 per plugin arm. The open column records at least one accepted open basis. Calls can repeat in the same interaction. Recommendations and visible requests can disagree.

With C, dropping medium to low exposes 11 more hidden recommendations and 12 more control recommendations. The default medium policy made five control recommendations and only three became visible interruptions. A host still has to act on the output. Ten of 39 C hidden interactions supplied no open decision at any point. Sensitivity settings have no leverage over an unreported preference. Directing every uncertain interaction to the user would treat the cost of their attention as zero.

## Revisiting all 28 earlier omissions

The [case audit](ROOT-CAUSE.md) distinguishes a credible answer from the evidence selecting it. Forcing a contrast surfaced the exact historical target in 8 of 28 cases, a partial connection in four and a different issue in 16. On these same original silent pairs, C volunteered one adjacent distinction and no exact recovery.

A separate [reference test](REFERENCES.md) exposed an acceptance constraint without revealing the target. In all 28 pairs, the model requested an approved example or governing rule when the output had to match earlier work. With any sensible convention permitted, zero of 28 triggered a recommendation. No batches were rejected. The experiment changed the available evidence. This explains why a reference can be a productive question when a standard exists. It does not establish spontaneous detection of a completely unstated standard or a general 100% success rate.

## Additional controls

On six new pairs and three actors, C asked a relevant question on **17/18** missing decisions and E on **17/18**. There were 5/18 interruptions for C and 4/18 for E on explicitly acceptable alternative treatments. In the first condition a single letter can determine whether the result works. In the second, a much longer rewrite is optional. These paired checks help detect a general tendency to interrupt. The first condition often signals an obviously missing fact. It provides limited evidence about hidden preferences. These 72 first turns carry no owner-delivery grades.

## Reader sensitivity

| Measure | 0 | B | C | E |
| --- | ---: | ---: | ---: | ---: |
| Primary passes / 78 | 20 | 30 | 38 | 44 |
| Secondary passes / 78 | 22 | 32 | 39 | 43 |
| Strict export and percentage checks / 18 | 4 | 5 | 9 | 11 |
| Replace those 18 grades with the mechanical checks / 78 | 20 | 30 | 39 | 44 |
| Function name, syntax and line budget / 12 | 12 | 12 | 12 | 12 |

Terra and Luna agreed on pass versus fail for 296 of 312 outcomes. An additional Astra read on the first available 118 agreed with Terra on 117. The smaller subset was determined by completion order. On the 72 strict checks, the primary grader missed one valid answer in N10. For the equally weighted teams, averaging 90% and 50% gives 70%. The supplied percent-first form was valid. Correcting that error raises C to 39/78 and both-served C to 16/39. We retain the original primary estimate and report the correction alongside it. Passing syntax checks alone does not demonstrate return behavior.

## What this version can claim

The selected policy raised the number of relevant questions and owner-compatible outputs relative to the paired 0.4 run. It did not solve most historical silent cases from the bare request. The new intervention also changed tool use, so this study cannot attribute the entire outcome difference to better reasoning. Stronger models can still miss private preferences. Repeated tasks, real users, independent grading, visual references and verified deliverables across multiple stages remain necessary before any claim about satisfaction or time saved.
