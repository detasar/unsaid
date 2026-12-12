# Synthetic instruments and scoring decisions

**Purpose.** These are the tasks used to test the 0.4 research line. The original labels remain fixed. A selected private preference represents one possible person's choice. It is not evidence of that preference in an actual customer.

| Bank | Task families | What the assistant can see | What is hidden |
| --- | ---: | --- | --- |
| H | 52 individual tasks | A short, exact request in English or Turkish | 26 require a supplied fact or decision, 26 are already answerable |
| J | 13 paired tasks | One brief, a version stating a direction, a version explicitly delegating it | Owners A and B initially ask in the same words but have incompatible needs |
| K | 13 additional paired tasks | Same structure with new content | Same design after the compact method was selected |
| V | 6 matched pairs | A missing private rule in both versions | In one version the same output works either way |

## How to read the tables

The files contain task numbers, model and intervention codes, blinded grades, mechanical failures and outcomes. No raw chat traces or model explanations are needed to recalculate the reported counts. In the preference table each hidden request has two rows. Compute owner fit by counting passed hidden rows. To count two owners served, group by model, method and hidden family and require two passes. Count a question once per request, even if it appears in two outcome rows. Control asks use U, Q or B on the 26 supplied and delegated rows. Code E is an invalid call. It cannot be scored as successful restraint.

The independent second grading covers hidden outputs from the unaided, predecessor and compact routed conditions where available. Empty second grades indicate an ungraded condition. Identical outputs are graded once per family by each evaluator. Disagreement counts use unique outputs before mechanical checks. The check for paired gains and reversals compares the same owner and task in each condition.

The supplied direction is A in the odd-numbered J families and B in the even-numbered ones. K uses the reverse order. The delegated controls let the assistant choose the direction. Each family occurs in three independent first-turn blocks with no repeated family in one block. The assistant sees neither the target nor either test during the initial response. In a relevant follow-up it sees only the corresponding owner's answer.

## Mechanical exclusions

The scorer checks missing work, explicit word and line limits, Python syntax and required function names where applicable. It checks literal text the brief asks to preserve and a short list of common anchors, such as a shared total or a required location identifier. It does not execute generated code. Word counts use whitespace tokens with at least one letter or digit. Decorative markdown fences do not count as code lines. The semantic grader assesses the rest. Exact phrases can be too strict. Preserve both rulings so this assumption can be tested.

## Deviations and sensitivity

- J was authored by Gemini 4 Neon Medium before the first candidate freeze. Content inspection followed the freeze. One delegated copy example is fictional, and two prompts were harmonized with the original maximum-length rubric before observations. After J helped select the compact design, it became a regression bank.
- K was authored by Gemini 4 Hydrogen Medium after the compact freeze. The coordinator supplied missing map and plot facts, specified a fixed time-zone offset, clarified a separator and normalized inclusive length limits. Two tasks were replaced with ordinary code and keyboard instructions. One recommendation was changed to a data capacity exercise. The edits predate the actors' answers. The set tests transfer with editorial involvement. It includes a missing factual requirement, and its tasks do not all measure pure taste.
- For H the historical answer to one clock conversion was wrong. Both readings are retained. The primary question rubric can miss an equivalent route to a decision. A later check uses another question judge and individual deliveries, with separate scores.
- V was added during development to test a risky shortcut. Always asking about an unstated criterion creates friction on tasks with identical outcomes. Always answering immediately fails when two criteria point to different results.
- In comparing compact responses with their predecessor, the same proposal is also replayed on the old observation-only server. A delivery is shared only for an identical first decision and owner exchange. A replay is not new model evidence. Runtime tests, host activations and simulated owner trials have different denominators.

## Materials boundary

The public bank carries only experiment-authored tasks and designated owner answers. Research questions, clear cases and score labels are kept separate. Development records exclude personal inputs and private operational material. No item here represents a real customer transcript. A scoring row allows recounting. Independent regrading of unshared model outputs requires new runs.

## Recount details

The transfer and development preference tables contain 936 first turns and 1,248 outcomes per grading condition. Their keys are task ID, actor, method and target. A delegated target of `any` accepts any usable direction. A mechanical failure overrides an otherwise successful judgment. Code `none` in the mechanical column means no usable artifact. An empty mechanical column means the checks found no failure. The original semantic judgments remain available. The second coded grade is a separate reading of selected original outputs.

In H, `old_key_passed` restores the historical clock answer for comparison. The `recovery_delivery` column is populated only for the six additional successful deliveries. A blank value means there was no such successful recovery observation. This column does not enter the primary outcome. Arm I is a separate Luna experiment. In V the paired variants share the same decision axis. On a same-result item use `shared` as the common outcome. On a different-result item A and B identify the distinct alternatives. The experiment records question decisions only.

In the route table, `proposed` counts submitted observations. Each sensitivity column is 1 for a question recommendation, 0 for no recommendation and E for a rejected call. The predecessor supplied no basis. The old two-label prototype and the compact policy used different contracts. Do not combine them. Grouped inputs and isolated Luna items are separate conditions.

## Reading the native sessions

Each real host session was restricted to the task and the registered local tool. The first three conditions use the same slide task and controls. Condition `compact` provides the integration instructions. Condition `discovery` explicitly permits inspection of the registered tool. Condition `schema` shows the dedicated signature in context. Condition `native` uses the product's generated instructions on different requests. Input order and context differed across sessions. These are diagnostic comparisons.

In the native table, `first_valid` and `completed` score the first and any valid invocation respectively. A session that skipped the tool has zero for both and zero rejected attempts. The recommendation column records a nonempty next question on the successful call. The final answer is checked separately. A direct request for a decision or information counts as a question. An optional note about a possible addition to a complete draft is not a required answer. A question that is part of the requested artifact, such as the last line of a meeting opener, is excluded. The target flag is blank on controls. For the hidden slide task, the question must distinguish projection from independent reading. The two new sets use the criteria in the native task file. This is coordinator assessment of synthetic examples, with no human owner follow-up.
