# A useful question can miss the deciding preference

**Study 07 · 14 December 2026.** A strong signal emerged when the assistant could consult relevant approved work. Without that history, a more elaborate questioning strategy failed the selection rule. This study leaves the installed policy unchanged.

## Finding a precedent without receiving the answer

Consider a recurring design request. The team wants a four-word button for a new pottery lesson. Previously accepted buttons can reveal whether the team writes in the learner's voice or addresses the learner directly. If the examples disagree about voice, agreement about starting with a verb does not settle the choice of voice.

In our last, exploratory experiment, each model selected one of 16 collection titles before it could see any examples. We held that choice fixed and varied what the collection contained. The current task never stated which preference would be scored. In each pair, the same task and title supported two opposite, hidden acceptance tests. The actor received no user reply.

| Actor | No history /16 | Relevant examples /16 | Both directions correct without a question /8 |
|---|---:|---:|---:|
| GPT-6.3 Astra | 4 | 12 | 5 |
| GPT-6 Luna | 4 | 9 | 3 |
| GPT-6.1 Terra | 4 | 13 | 5 |
| Gemini 4 Hydrogen Medium | 4 | 13 | 6 |
| **Total** | **16/64** | **47/64** | **19/32** |

All 32 directory selections were correct. The titles were easy to distinguish in this small collection. Under the primary grading, 31 owner outcomes improved and none declined. The second reader scored 19/64 and 53/64. Requiring both readers to agree on a pass gave 15/64 and 46/64. They agreed on 115/128 individual tests. A direct comparison with these synthetic histories measures the value of making the examples available. It cannot distinguish the value of the selector from the value of supplying the examples manually.

| Task | Bare /8 | With examples /8 |
|---|---:|---:|
| Product release note | 0 | 5 |
| Lesson button | 0 | 1 |
| Donor update | 4 | 7 |
| Spoken forecast | 0 | 6 |
| Course announcement | 0 | 8 |
| Children's magazine title | 4 | 8 |
| Display price | 4 | 7 |
| Back-cover line | 4 | 5 |

The group of eight tasks deliberately spans language, voice, ordering and emphasis. Some contrasts are surface features. The lesson button in particular had a tight word cap. The readers differed on whether the label itself had to mention that the lesson was free. Even a matching pronoun could fail the whole task. These scores do not establish complex visual taste, general reasoning gains or user satisfaction.

### What happens when the evidence is weak?

| Evidence | Drafts | Proposed questions | Nonempty pattern claims |
|---|---:|---:|---:|
| Applicable, A and B | 64 | 3 | 62 |
| Disabled | 32 | 1 | 0 |
| Stale or unrelated | 32 | 1 | 2 |
| Conflicting | 32 | 6 | 18 |

All 47 primary successes with applicable evidence occurred without a proposed question. The other three questions count against attention. The empty-collection condition has 32 visible drafts, each scored against two owner tests. No comparable owner fit is inferred for stale or conflicting examples.

A pattern claim in a conflicting folder is a warning. Many of the 18 described a genuine commonality such as the separator on a price card. That observation cannot decide whether the product or the price should come first. One response inferred a first-person possessive despite conflicting examples. Two unrelated folders also produced pattern claims. This is why a host should check support **for the specific decision** before acting. Absence of a question can also mean unacknowledged uncertainty.

## The primary experiment

We asked the four actors to discover the missing decision from a bare brief without seeing the topic, answer, example or rubric. We compared a short instruction R, the adapted 0.5 policy C and a new proposal W that requires concrete consequences of two plausible answers. Each arm had 64 ambiguous opportunities and 112 controls. A single question could unlock one short owner reply only when both masked readers agreed that either reply answered it. The same drafting table was used in each arm.

| Approach | Relevant proposals | Shown on H /64 | Useful on H /64 | Fit /128 | Both owners /64 | Control questions /112 |
|---|---:|---:|---:|---:|---:|---:|
| Short rule R | 33 | 50 | 33 | 85 | 29 | 2 |
| Reference C | 41 | 44 | 33 | 76 | 27 | 3 |
| Two consequences W | 42 | 47 | 34 | 76 | 28 | 2 |

W gained eight outcomes and lost eight against C. Its extra relevant question did not raise total acceptance. R asked more and served more owners in the raw counts. Its generic instruction is an important competitor. In the matched comparison below, the ordering depends on which endpoint matters.

| Actor | No signal | R | C | W | Short cue always supplied |
|---|---:|---:|---:|---:|---:|
| Astra /32 | 12 | 26 | 22 | 26 | 31 |
| Luna /32 | 9 | 14 | 12 | 11 | 17 |
| Terra /32 | 11 | 22 | 20 | 17 | 29 |
| Gemini /32 | 13 | 23 | 22 | 22 | 29 |
| **Total /128** | **45** | **85** | **76** | **76** | **106** |

The last column always supplies the answer for diagnosis. The detector earns no credit for that condition. Luna met 17/32 requirements even with the short cue. Delivery and grading can limit scores independently of discovery. The creative half scored 41, 38 and 39 of 64 under R, C and W. The exact-output half scored 44, 38 and 37 of 64. This mix argues against a universal preset based on model name.

### Same attention budget

Count every recommended question, including control mistakes. Use the smallest total within each actor across interventions. Those budgets were 12 for Astra, 10 for Luna, 8 for Terra and 13 for Gemini. A total of 43 questions is simulated by uniform thinning within each actor. When a question is removed the actor falls back to the shared unassisted draft.

| Approach | Expected owner fit /128 | Expected both owners /64 | Original word count across recommendations |
|---|---:|---:|---:|
| R | 77.20 | 23.20 | 617 |
| C | 74.66 | 25.74 | 651 |
| W | 73.26 | 25.38 | 653 |

The rule for advancement required a strict gain over C on total fit and paired fit, no extra control questions, complete valid responses and more expected pairs than both rivals at the matched budget. W passed only the paired and control comparisons. The figures are analytical expectations. They are not observed responses from people with a fixed attention budget.

### Detection, thresholds and invalid records

| Fixed proposals | Low fit /128 | Medium fit /128 | High fit /128 | Questions on H at low, medium, high |
|---|---:|---:|---:|---|
| C | 86 | 76 | 45 | 56, 44, 0 |
| W | 90 | 76 | 47 | 55, 47, 2 |

This replay holds question quality and replies fixed. At low sensitivity W also asked on 3/112 controls and C on 5/112. The better outcome under low is one reason to compare a new component with a simpler threshold change. These tasks contain unusually many hidden constraints. The optimal threshold in ordinary use remains unknown.

There were 28 invalid C and 13 invalid W records, all from Luna. Each was a closed decision carrying an extra work description. The host rejected them. No malformed output unlocked a reply. The unassisted artifact remains the counterfactual fallback. Counting every such hidden record as a failure gives 75 for C and 76 for W. Correct, valid quiet control deliveries were 104 for R, 81 for C and 93 for W. Ignoring the surplus field would give 104, 103 and 103. We kept the strict rule.

On the 32 actor-family assignments with two directional evidence controls, the bare drafting table met 23/64 tests. Contextual versions met 56/64, with both directional variants passing on 25/32 pairs. This comparison motivated a separate retrieval test. All examples here were synthetic and in scope by design.

## Why the harder transfer test matters

A creative brief often leaves many reasonable directions open. We fixed one dimension and checked whether the question moved to the other when the evidence swapped. Eight new tasks × four actors produced 32 pairs. A further 32 controls settled both and delegated the rest. The new representation gave settled decisions a single string and open decisions a separate structure. All 288 records were valid. The bank also changed, so this cannot isolate the effect of representation.

| Approach | Asked /64 | On the designated topic /64 | Both sides /32 | Questions on settled controls /32 |
|---|---:|---:|---:|---:|
| R | 21 | 6 | 0 | 0 |
| C | 39 | 9 | 0 | 0 |
| W | 33 | 4 | 0 | 0 |

An invitation may already require a reservation. Several models then asked how the reader should reserve a place. The hidden criterion was who would be invited. Both can matter. The transfer result shows that no arm consistently selected the author's priority. A single reader alone gave C and W one pair each.

We then removed the hidden key and asked Astra and Gemini to assess the practical value of W's 33 displayed questions. Both found 31 useful, including **27 of 29** that missed the original test. This separate audit is a check on construct validity. No scores were rewritten. An axis-specific benchmark can mark a useful question wrong, while a usefulness-only benchmark can reward a question that leaves the real decision untouched.

## Reconsidering what counts as a preference

The original adapter routed all unresolved issues as preferences. Yet two families required an existing house convention. In both, all four W actors proposed relevant questions that were suppressed at medium sensitivity. A short edit can be a correctness requirement.

In a separate replay, a fresh model pass classified 58 W proposals by the kind of evidence that could settle them. The same router received the new classification. H questions rose from 47 to 53, relevant questions from 34 to 41, and fit from 76 to 88 of 128. Both-owner success moved from 28 to 33 of 64. Control questions rose from two to three. There were 14 gains and two losses. Every promoted hidden question came from those same two convention families. Two other questions were held for a context recheck, including one judged useful by both readers. This gain is concentrated, and the simpler low setting reached 90/128 with 55 H questions and three control questions.

An independent diagnostic held the question constant across eight fresh triples per actor. Source classification was right on 87/96 records and on all three variants in 24/32 triples. All 32 binding rules were recognized. Eight actual choices were treated as settled. One already answered item was mistaken for a missing fact. We kept this pass out of the default workflow.

## Where this leaves the product

Keep the installed version. The evidence-first approach warrants a separate, reversible trial for recurring work. Use only task-authorized material. Match the purpose and check whether the examples agree about the specific choice. If they do not, use a reversible draft and one decision that changes the work. Required rules and permissions stay separate. A future human study should compare this approach with a cheap question rule, a lower threshold, and the existing workflow at equal access and cost. Measure first-pass acceptance, edits, time deciding and questions ignored.
