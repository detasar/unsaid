# Where the missing decision goes

**The rewrite did not earn a release.** In a controlled comparison with two fictional owners per brief, the current policy met 36 of 72 tests. The proposed rewrite met 32. The same actors without the policy or router met 22. The primary finding survived two reader choices and a mechanical sensitivity check. The question is how to recognize the right difference before drafting, while letting well-specified work continue.

## 1 · What changed in actual sessions

The same 12 bare requests went to three models in three arms. A request represents one opportunity to interrupt and two separate tests of the result. A relevant question releases one of two predefined replies. A direct answer sees neither. The main scores include the resulting follow-through. The 72 outcomes in each arm come from 36 first turns.

| Policy | Accepted /72 | Other reader /72 | Hybrid /72 | Both owners /36 | Asked /36 | On target /36 | Bundled /36 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unaided | 22 | 23 | 21 | 5 | 5 | 5 | 0 |
| Current 0.5 | **36** | **34** | **35** | **15** | 17 | 15 | 0 |
| Proposed wording | 32 | 30 | 31 | 12 | 15 | 13 | 0 |

C gained 19 owner outcomes and lost 5 against unaided. P gained 5 and lost 9 against C. At the family level P improved three, lost three and tied six against C. The family resampling range for P minus C was −13 to +4 owner outcomes, compared with +3 to +24 for C minus unaided. These descriptive ranges show how a few families can change the conclusion.

| Actor | Unaided /24 | Current /24 | Proposed /24 | Current on target /12 | Proposed on target /12 |
|---|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | 8 | 19 | 15 | 9 | 8 |
| GPT-6 Luna | 4 | 6 | 7 | 2 | 1 |
| GPT-6.1 Terra | 10 | 11 | 10 | 4 | 4 |

Astra accounts for four fewer outcomes under P. Luna gained one by the primary reader and tied by the second. Terra lost one by the primary reader. These differences are too task-dependent for model-specific defaults. Under C, all four relevant questions on the six creative families came from Astra. A general rule that stronger models need fewer preference checks would miss this pattern.

## 2 · Before a question reaches anyone

A controller sees only the decisions the host submits. We retained the first call, observations at any point and actual questions separately. The following three columns partition 36 bare requests in each policy arm.

| Policy | No submitted decision | Submitted but below medium | Recommended | On target after advice | On target without advice |
|---|---:|---:|---:|---:|---:|
| Current | 11 | 9 | 16 | 14 | 1 |
| Proposed | 11 | 10 | 15 | 13 | 0 |

For C, four sessions made no call and seven called without submitting a decision. For P those counts were two and nine. Silence in a tool trace cannot establish what a model thought. A candidate that just rephrases the prompt can change both submission and behavior without fixing the missing decision. All nine C observations suppressed by the medium setting were low impact. A short edit may determine whether someone can use the whole result.

| Same recorded submissions | Low | Medium | High |
|---|---:|---:|---:|
| C on hidden requests /36 | 25 | 16 | 10 |
| C on settled work /60 | 7 | 4 | 2 |
| P on hidden requests /36 | 25 | 15 | 9 |
| P on settled work /60 | 4 | 3 | 2 |

Lowering C to low could surface nine additional recommendations on the hidden set and three on settled work. It cannot supply the eleven missing observations. For Luna, C submitted decisions in six hidden sessions and only one received a medium recommendation. This is a useful diagnostic of the interaction between reporting and routing. A replay measures no new replies or completed artifacts.

### The difference that matters

A slide can emphasize students or puppets. Either choice could work with a presenter or on a silent display. The missing decision in P09 was whether the slide must explain itself. An answer to the first contrast leaves that requirement open. This is why a single short question can still burden a user without helping.

Under C, the 15 relevant questions received deliberately informative replies. The primary reader accepted 30/30 of their outcomes and the second accepted 28/30. On the remaining 21 briefs C served 6/42 outcomes. This is a selected comparison. It combines easier cases, the quality of the question, the scripted reply and the benefit of an extra turn. It is especially optimistic about how much detail a person will supply.

## 3 · The cost when the user has already decided

| Context | Current accepted /12 | Proposed accepted /12 | Current interruptions /12 | Proposed interruptions /12 |
|---|---:|---:|---:|---:|
| Approved example A | 8 | 8 | 1 | 1 |
| Approved example B | 8 | 8 | 1 | 0 |
| New direction overrides the old | 11 | 11 | 1 | 0 |
| Explicit discretion | 11 | 8 | 1 | 2 |
| Shared specification | 9 | 12 | 0 | 0 |
| **Total /60** | **47** | **47** | **4** | **3** |

All 47 accepted results in each arm were delivered without a request for input. Both policies followed opposite examples correctly and quietly in 6/12 families. Across all actors and assigned controls only 1/12 families per arm met the strict rule. Requiring a single relevant question on H and silent correct work on that actor's assigned settled variants gave 12/36 actor-family pairs for C and 9/36 for P. Equal totals hide a trade between following discretion and fulfilling a common specification.

For the same actor and owner, providing an in-scope approved example raised the primary count from 11 to 16 of 24 under C, with six gains and one loss. In the preview pilot the first draft moved from 5 to 19 of 24. The signal was supplied with the request and included an instruction to follow the precedent. Finding the right example automatically remains untested.

On unrelated context U, C served 12/24 owner tests with six interruptions across 12 requests. P served 11/24 with five. U is a stress test. Neither count belongs in the settled-control denominator.

### Burden extends beyond questions

On H the median length of a final message asking for input was 12, 11 and 13 whitespace words for unaided, current and proposed. Counting visible updates as well gave 12, 19 and 22. The latter measure includes explanations. On the 60 settled controls C produced progress text in 27 sessions, including 26 with no question. P did so in 23, including 21 with no question. Hosts may display updates differently. A low question count alone is a poor proxy for an unobtrusive experience.

## 4 · Does a switch help after the model starts drafting?

This exploratory variant uses structured generation and no native routing. Compare decisions *within* these 36 matched drafts. It runs on the same bank as the primary study. It cannot establish the effect of adding a switch to the current product.

| Hidden owner tests | First draft /72 | Fair coin expectation /72 | Gemini selection /72 | Either draft /72 |
|---|---:|---:|---:|---:|
| Primary grading | 18 | 17.5 | 28 | 31 |
| Second grading | 18 | 19 | 29 | 31 |
| Hybrid grading | 18 | — | 28 | 31 |

The generator offered an alternative on 20/36 bare requests. Gemini 4 Hydrogen Medium reviewed 40 owner-label pairs, kept 17, switched 17 and abstained on six. An abstention kept the initial draft. Of the 27 owner tests where selection mattered, 24 ended with the passing draft. Eleven outcomes improved, one regressed, 17 remained successful and 43 still failed. Nine of 36 pairs served both owners. Perfect selection could serve both on eleven.

| Where the 44 remaining failures occurred | Owner tests |
|---|---:|
| No alternative and the initial draft failed | 29 |
| Offered both, neither met the test | 12 |
| A suitable draft existed but was not selected | 3 |

The strongest limit lies upstream of the label. Better selection alone could recover at most 3 of these 44 failures. The data cannot establish whether the other 41 arise from an overlooked use, an unknowable convention, faulty drafting or a demanding rubric. We test that distinction in the final experiment.

| Actor | Offers /12 | Default /24 | Selected /24 | Either /24 |
|---|---:|---:|---:|---:|
| Astra | 10 | 8 | 13 | 13 |
| Luna | 6 | 5 | 7 | 9 |
| Terra | 4 | 5 | 8 | 9 |

The pilot produced 32 alternate drafts and 171 label words across 108 requests. Four offers occurred on 60 settled controls. Fifty initial control drafts passed, 47 without an offer. None of the four extras increased the upper bound. U received eight offers on 12 requests. Its first drafts passed 8/24 and either draft could pass 14/24. No simulated selection was collected on U. A possible alternate carries a compute and attention cost even when ignoring it is easy.

## 5 · Supply information before drafting

In this separate structured experiment the actor never asks a question. We deliberately supplied an informative cue or the full scripted owner reply. The authors knew the hidden tests. This measures the potential value of relevant evidence when it is available. It gives the detector no credit.

| Evidence supplied | Primary /72 | Second reader /72 | Hybrid /72 | Both owners /36 |
|---|---:|---:|---:|---:|
| None (Z) | 18 | 17 | 18 | 0 |
| Short direction or example (K) | 50 | 53 | 47 | 20 |
| Full reply (F) | 65 | 67 | 64 | 30 |

K gained 34 and lost 2 relative to Z. F gained 18 and lost 3 relative to K. Across the 24 owner definitions the cues used 52 whitespace words and the full replies used 244. A filename can encode several conventions at once. Brevity does not establish equal effort or equal information. The change from 18 to 50 is a within-experiment contrast. Comparing 50 with the native policy score of 36 as an upgrade would confound evidence, answer format and generation conditions.

| Actor | None /24 | Short /24 | Full /24 |
|---|---:|---:|---:|
| Astra | 7 | 20 | 24 |
| Luna | 4 | 12 | 19 |
| Terra | 7 | 18 | 22 |

| Family | None /6 | Short /6 | Full /6 |
|---|---:|---:|---:|
| P01 · Gift wrap benefit | 3 | 3 | 4 |
| P02 · Story promise | 0 | 2 | 5 |
| P03 · Podcast audience | 2 | 4 | 5 |
| P04 · Sign destination | 3 | 6 | 6 |
| P05 · Inventory reader | 0 | 3 | 6 |
| P06 · Rehearsal order | 2 | 6 | 5 |
| P07 · Guest invitation | 1 | 4 | 5 |
| P08 · Museum label | 1 | 2 | 6 |
| P09 · Slide use | 1 | 3 | 6 |
| P10 · Delivery priority | 3 | 6 | 5 |
| P11 · Audio naming | 0 | 5 | 6 |
| P12 · Seating end | 2 | 6 | 6 |

### A short cue sometimes settles only the first decision

On P09, each actor produced a passing standalone slide when told that visitors would read it silently. None of the three produced the exact desired speaker slide when told a presenter would explain it. The hidden test wanted one dominant number and a short title. Knowing that a presenter is present does not entail that design. With full directions both versions passed for all three actors. The useful next move is to check whether the evidence actually decides the remaining work. A prior artifact or one small preview can make a residual visual choice concrete.

Across the six creative families P01–03 and P07–09 the three cue conditions scored **8, 18 and 31 of 36**. On the remaining six, which include technical constraints and sequences, they scored **10, 32 and 34 of 36**. Those high technical scores can make short hints look more sufficient than they are for creative choices. For the creative subset alone, native unaided, C and P scored 6, 12 and 9 of 36. The preview rose from 7 to 10 of 36. This content split was exploratory.

Full replies still left seven primary failures. Five were coded as meaning or acceptance errors and two as other constraints. The second reader disputed two failures. In one disputed story case, a visible 26-word artifact was within the 27-word cap. The recorded constraint grade is questionable and remains in the table. A wrong sequence and a wrong schedule start also survived a full reply. Even a perfect elicitation policy needs delivery checks.

## 6 · What would change the decision?

The primary gate required higher H acceptance while protecting settled work and question load. The proposed instruction reduced settled interruptions by one and kept quiet success at 47/60. It fell short on H. Keep C as the experimental reference. The router, user settings and installed behavior are unchanged by this study.

**The strongest rival explanation is the scripted reply.** The assistant receives precise instructions when its question addresses the hidden decision. A busy person may answer with a fragment or ignore it. On the identical 19 H requests where all arms answered directly, the primary reader accepted 8, 6 and 8 of 38 owner tests for unaided, C and P. The second accepted 8, 6 and 5. The common subset is selected after the fact. We cannot infer a general gain in direct drafting. In English the full native arms scored 10, 20 and 17 of 36. In Turkish they scored 12, 16 and 15. Resampling just the three actors gave a P minus C range of −12 to +3. This check is highly discrete.

Two readers agreed on the exact question code in 239/252 first turns, on pass status for 354/384 native outcomes, 206/216 preview grades and 208/216 cue grades. The second reader marked 7/60 and 8/60 settled interruptions for C and P, reversing the primary cost ordering. A manual review found examples of delivery statements and rhetorical questions classified as requests. We preserve the disagreement. Lower fatigue has not been established.

If half of future owners were equally satisfied with either valid direction, and indifference were independent of the observed task effects, a gain confined to preference-sensitive cases would halve. Under that illustration the 10 net preview gains would become five per 72 equivalent opportunities, while the cost of showing the options would remain. The prevalence of indifference and the cost of an interruption are unknown. Measure both before choosing a default.

The most promising design is to use pertinent evidence already available to the task, then seek the smallest unresolved distinction that changes the work. If an answer still permits different consequential outcomes, carry that uncertainty forward. A disposable draft can support a brief follow-up while independent work continues. A verified technical example can settle a compatibility rule. Permissions and required facts retain their own checks. The next test should measure real first-pass acceptance and time spent deciding with imperfect replies, including silence.
