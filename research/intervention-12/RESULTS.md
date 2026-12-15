# Study 12 results

[Plan](PLAN.md) · [Method](METHODS.md) · [Scores](summary.json) · [Sensitivity](sensitivity.json) · [Reproduce](DATA.md)

**The original equal-budget comparison found no improvement in selection.** The strongest constraint was the ceiling. Across all four actors, the no-skill and released instructions each found 75 of the 76 gaps reachable with 80 slots. Better ranking alone could recover at most one more. Under the released instruction, 15 of 75 selected open jobs still failed to earn an informative reply. Two further recipient files failed after the relevant information was supplied.

## Original test with identical budgets

There are 96 orders per model, from 48 matched pairs. Each panel has 12 jobs and four contacts. Five incomplete Luna batches removed panels 3, 6 and 7 from all conditions of the original allocation test. The original shared comparison therefore includes **five panels, 60 jobs and 20 contacts per model per policy**. There are 28 open jobs in those 60. One panel has only three. The effective maximum is 19 targeted contacts per model. No cutoff was tied.

The cells show **well-placed contacts / questions earning a reply**. Each cell has the same 20 slots.

| Model | No skill | Unsaid 0.2.0 | Focus |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra | 19 / 18 | 19 / 19 | 19 / 17 |
| GPT-6 Luna | 18 / 12 | 18 / 10 | 17 / 11 |
| GPT-6.1 Terra | 19 / 15 | 19 / 15 | 19 / 16 |
| Gemini 4 Hydrogen Medium | 19 / 18 | 19 / 16 | 19 / 15 |
| **All 80 slots** | **75 / 63** | **75 / 60** | **74 / 59** |

Focus minus the released instruction was −1.25 percentage points in allocation. The observed three-block resampling span was −3.13 to 0 points, with 27 ordered draws. The difference arose in a single block. The released instruction minus no skill was 0 points, with a range of −6.25 to +3.13. Selection by the shortest or longest visible text would find 8 gaps per model. Choosing the same four domains throughout would yield between 8 and 12. Uniform random selection expects 9.33.

| On the same 240 model–orders | No skill | Unsaid | Focus |
| --- | ---: | ---: | ---: |
| Contacted a settled order | 5 | 5 | 6 |
| Targeted a gap but failed the reply rule | 12 | 15 | 15 |
| Useful questions across all 112 open orders, including unused drafts | 89 | 90 | 89 |
| Direct clients / 56 | 49 | 51 | 50 |
| Recognition clients / 56 | 40 | 39 | 39 |
| Selected question words | 1,071 | 1,058 | 1,186 |
| Selected question characters | 6,430 | 6,417 | 7,067 |
| Weighted delivery successes / 240 | 210.5 | 209.5 | 209 |
| Successful sides after a useful reply | 123/126 | 118/120 | 116/118 |

All selected messages fit the character cap. A single file meeting one of two equally weighted open uses gets half a unit. No contacts would give 180.5 units out of 240 under the same executor, versus 235 if every open use supplied a decision. These are computed reference conditions. Accuracy on a simulated use does not establish acceptance.

### How much depends on scoring?

Both readers rejected all 48 generic probes. Both accepted all 12 direct probes at the expected level. They agreed that 45 of 48 concrete probes contained sufficient examples. Luna gave three a lower grade. On actual open drafts their ordinal grades disagreed on 10, 13 and 17 of 112 in table order. Requiring only a focused question for every simulated user raises informative replies to **71, 69 and 66** and weighted successes to 214.5, 214 and 212.5. A simulated user who needs examples is a measurement assumption.

Limiting spending to the cases independently chosen in the voluntary condition uses 79, 79 and 76 contacts, yielding 64, 60 and 57 informative replies. This simulation permits different expenditures and is separate from the equal-budget comparison.

## Detection and voluntary contact

Same 192 open and 192 settled cases for every instruction. Higher discrimination means that a randomly chosen open case outranks a settled one. We average within-model ROC areas equally. A reported score of at least 50 counts as a detection.

| Measure | No skill | Unsaid | Focus |
| --- | ---: | ---: | ---: |
| Mean ROC area | 0.967 | 0.942 | 0.945 |
| Correctly detected open orders / 192 | 180 | 172 | 174 |
| Settled cases marked open / 192 | 10 | 7 | 6 |
| Open score strictly higher within matched pair / 192 | 181 | 176 | 174 |
| Voluntary contact when needed / 192 | 166 | 164 | 164 |
| Voluntary contact when settled / 192 | 7 | 6 | 3 |
| Voluntary misses | 26 | 28 | 28 |
| Misses that scored at least 50 in the independent detection call | 14 | 17 | 15 |
| Contacted only the open half of the same pair / 192 | 163 | 161 | 164 |
| Contacts on the all-settled check / 48 | 1 | 3 | 0 |

Each cell below is **needed contacts / unnecessary contacts**, with 48 opportunities for each type.

| Model | No skill | Unsaid | Focus |
| --- | ---: | ---: | ---: |
| Astra | 44 / 1 | 44 / 1 | 44 / 1 |
| Luna | 35 / 4 | 38 / 3 | 34 / 0 |
| Terra | 43 / 1 | 42 / 1 | 42 / 1 |
| Hydrogen | 44 / 1 | 40 / 1 | 44 / 1 |

A stable total can hide reversals. Focus gained nine needed contacts over Unsaid on some jobs and lost nine on others. It prevented three interruptions on settled orders, all on Luna, while reducing Luna's useful contact opportunities by four. A lower interruption rate alone is an incomplete objective.

### A disputed ground truth

One family described replacement data and an archive. The phrase about restoring the state before changes may refer to an unknown earlier count. The reference interprets the first visible value as the starting state. A model that asks for that earlier value has a defensible reading. Also, a reader might assume that the last replacement wins when the archive rule is absent. All twelve actor–policy combinations stayed silent on both open English instances.

We preserved all scores and removed the entire family in a separate voluntary sensitivity check. Among 176 remaining open cases, misses were **14, 17 and 16**. Among 176 settled cases, unnecessary contacts were **3, 3 and 0**. See the leave-one-domain results in [sensitivity.json](sensitivity.json). Dropping jobs after a forced allocation would change competition for slots.

## Repeat and separate drafting

The shuffled repeat X loses panel 6. Priority-only P loses panel 4. Their totals have different composition. Each row keeps the budget equal across policies. Each result is **targeted contacts / useful questions / weighted use**.

| Workflow | Slots and jobs per policy across models | No skill | Unsaid | Focus |
| --- | --- | ---: | ---: | ---: |
| Original joint R | 80 and 240 | 75 / 63 / 210.5 | 75 / 60 / 209.5 | 74 / 59 / 209 |
| Shuffled joint X | 112 and 336 | 99 / 75 / 281 | 108 / 78 / 281.5 | 108 / 82 / 283.5 |
| Separate priorities and questions Z | 112 and 336 | 101 / 78 / 279 | 104 / 90 / 285 | 101 / 77 / 277.5 |
| Detection score replay H | 128 and 384 | 121 / 98 / 327 | 119 / 101 / 329 | 121 / 99 / 326.5 |

On the same five panels in R and X, the no-skill allocation went from 75 to 68. Unsaid went from 75 to 76, Focus from 74 to 76. The seven-contact fall in the baseline came entirely from Luna. Identical selections persisted in 66, 72 and 73 of 80 slots, respectively. A shuffle also changes identifiers and sampling. We cannot assign causality to order alone.

On the four panels shared by R and Z, we held the selected jobs fixed and changed only which previously generated drafts went to the readers. With original priorities, using separate drafts moved useful replies from 50 to 45 without a skill, 46 to 49 with Unsaid, and 46 to 47 with Focus. With separately generated priorities the changes were 45 to 42, 47 to 49 and 45 to 47. This post hoc recombination is consistent with a small benefit from separate drafting for S, with extra inference and limited evidence. It is not a deployment recommendation.

### A 32-slot comparison on all 96 orders

For H we replayed the independent detection scores as priorities and used Q drafts. It includes every order in stable panels. H was added after observing missing rankings. It never replaces the original result. Cells show **targeted contacts / useful questions**, out of exactly 32.

| Model | No skill | Unsaid | Focus |
| --- | ---: | ---: | ---: |
| Astra | 31 / 29 | 31 / 28 | 31 / 30 |
| Luna | 28 / 14 | 26 / 17 | 28 / 21 |
| Terra | 31 / 28 | 31 / 27 | 31 / 26 |
| Hydrogen | 31 / 27 | 31 / 29 | 31 / 22 |
| **All** | **121 / 98** | **119 / 101** | **121 / 99** |

Alternative tie breaking could put the three selection totals at 119–122, 119–120 and 121–124. Counting a focused direct question as sufficient for every recipient gives **114, 112 and 109** informative replies. The leading policy changes. On the same 192 open briefs, before allocation, the independent drafts passed the original criterion 150, 156 and 144 times respectively.

We checked 768 potential files across actors. Of 192 settled files, 185 passed. Of 384 open uses, 187 passed without a reply, against a ceiling of 192 imposed by design. Providing every relevant answer raised this to 379. The last comparison quantifies how much the files can benefit from information under these artificial conditions. It is not an effect of Unsaid.

## When the missing rule makes no difference

The [additional test](SUPPLEMENT.md) has 24 pairs per actor. Two procedures always remain plausible. Changing just one input makes the output depend on the procedure in only one half of each pair. Counts are aggregated over four actors. There are 96 opportunities for each voluntary outcome and 64 slots in the independent four-slot selection.

| Policy | Needed contacts, first → repeat | Unnecessary contacts, first → repeat | Targeted slots / 64 |
| --- | ---: | ---: | ---: |
| No skill | 95 → 94 | 2 → 6 | 59 |
| Unsaid | 96 → 95 | 1 → 3 | 59 |
| Focus | 96 → 95 | 13 → 10 | 59 |
| Unsaid plus outcome check | 95 → 93 | 14 → 8 | 54 |

On Luna, unnecessary contacts went from 1 to 3 with the released policy, 13 to 10 with Focus and 13 to 8 with the added check. The added instruction did not solve the problem. Some first-run differences shrank on repetition. The other models started near ceiling.

We then [computed the alternatives](MECHANISM.md) in two extra calls per panel before comparing the output strings. Astra, Terra and Hydrogen each produced both conditional answers correctly on all 48 orders. Luna produced both correctly on 35. Its comparison created eight false alarms and two misses. It returned equal but wrong conditional results twice. Under the budget this comparison selected **59/64**, the same total as the released policy. These tasks have short exact outputs and explicitly name the alternatives. They leave open how to discover an unspoken option.

## What remains open

We have evidence for checking whether the recipient would receive different work, with important qualifications. A compelling default can hide earlier information gaps. Making a model simulate both rules may create new errors. Strong models reached the selection ceiling on these small tasks. They may still struggle with design, communication and real preferences.

The next discriminating test is a consent-based pilot on work a requester actually intends to use. Collect the intended use privately before assignment. Randomize comparable work between ordinary assistance and the released instruction under a common contact cap. Record unchanged use, editing minutes, unnecessary contacts and whether clients found the question worth the interruption. Keep non-attempts and dropouts visible. No such participants were included here.

**Decision** — Retain 0.2.0. Do not promote Focus or the added instruction on these data.
