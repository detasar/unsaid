# Methods, diagnostics and evidence limits

**14 December 2026.** We fixed the main instrument before model collection in [the primary plan](PROTOCOL.md) and recorded three later amendments before their own runs. Each freeze is local. A digest detects later changes and does not establish a public registration date. All tasks and owner instructions are fictional. No personal profile, private document, live recipient, human participant or production action entered the experiment.

## What the models received

| Code | Actor | Interface |
|---|---|---|
| A | GPT-6.3 Astra | Codex CLI 0.177.4 |
| L | GPT-6 Luna | Codex CLI 0.177.4 |
| T | GPT-6.1 Terra | Codex CLI 0.177.4 |
| G | Gemini 4 Hydrogen Medium | Official Antigravity text assistant |

The GPT actors used medium reasoning effort in temporary read-only sessions with a JSON response schema. Tools, search, project instructions, persistent memory and outside actions were excluded. Gemini responded to the same synthetic records and field instructions through the signed-in assistant with strict tool restrictions. The host validated the required record keys and field types. Provider interfaces and output constraints differ. The scripts expose the tested conditions, not access credentials or account configuration.

For model synthesis Gemini 4 Neon Medium was a design critic before the main study and again before the last extension. It recommended non-leaking owner responses, a cheaper rival, matched attention budgets, blinded scoring, and absent or misleading precedent controls. It did not generate the primary answer key or serve as the Gemini test actor.

The study harness recorded 371 completed model batches, including grading, application checks and diagnostic runs. This is a count of calls, not independent users. There were 47 Astra, 145 Luna, 132 Terra and 47 Hydrogen batches. The two separate Neon reviews are excluded. Sampling was not seeded at the provider. All results are single-run descriptive measurements with shared tasks, readers and cached draft outcomes.

## Main comparison

[design.py](design.py) generates 44 first-turn briefs per actor from [tasks.json](tasks.json). A and B carry opposite contextual signals, D delegates, S specifies, N is an independent clear task, and H contains the bare request. Each actor sees all H requests and a rotating selection of controls. Only the request and the assigned intervention are given to the detector. Do not send the full bank to an actor. The host, unlike a production assistant, can access hidden labels for scoring.

R is a question-or-proceed instruction. C loads the exact [portable integration](https://github.com/detasar/unsaid/blob/29624be9857ef348f7a6dfb986a2b5399e74fabd/integrations/AGENTS.md) and requests a single proposal. W uses the consequence pair in [decision.py](decision.py). C and W pass through the original local Python router on separate synthetic jobs. They have the same policy settings and no personal state. An isolated ledger supplies the default practical resolution, medium sensitivity and ownership. A single open issue is presented to the router as a user-owned source of information. The main experiment does not distinguish fact from preference. We audit that assumption separately.

First-turn proposals were batched in groups of up to eight unrelated families, one arm per batch, with opaque shuffled identifiers. Direct drafts and short-cue counterfactuals used up to nine unrelated families per batch. The model saw the brief, plus only one short owner answer in the cue condition. We did not give it an acceptance rubric. Actual handling of partial replies, tool discovery, long conversations and notifications were outside this experiment.

The 528 first-turn decisions share a table of 304 generated artifacts. H has a single bare draft and a draft under each owner signal. We grade the same bare artifact twice, giving 256 H tests. The 112 controls bring the total to 368. The 184 literal checks are deterministic. The remaining 184 are semantic tests, with duplicates removed before reader calls and the same labels restored for counting. Two masked readers use [rubric.py](rubric.py) to judge artifact fit and question quality separately. No candidate output was executed.

- **Question audit.** Y means one question that would admit both short replies and distinguish the directions. B means more than one decision. O includes off-topic or incomplete requests. The primary comparison requires two Y votes. If the proposed question never reaches the user, it cannot earn a reply. No-response, wrong-axis and structurally invalid paths retain the bare draft for this comparison. They earn no interaction credit.
- **Artifact audit.** Primary grades are from Terra and secondary grades from Luna. Independent semantic tests receive the original request, one acceptance criterion and an artifact. Literal tests require the specified answer, with limited display normalization. No exact-match rule is used for creative writing.
- **Reader sensitivity.** The question readers agreed on 135/161 proposed H labels. Semantic pass decisions agreed on 176/184 main tests. With only Terra judging the question, R, C and W score 89, 78 and 77 of 128. With only Luna judging the question, they score 86, 77 and 77. Keeping the joint question gate but changing the artifact reader to Luna yields 85, 78 and 76. Reader overlap with the actors and bilingual batching are possible sources of dependence.
- **Attention.** A routed question is counted before any reply. Words use whitespace and include all visible choices in that question. The two readers reviewed hidden questions. Any B vote counted toward the bundle indicator. R, C and W had five, two and two flagged bundles. Median lengths across recommendations were 12, 14 and 13 words. No actual reading time or subjective fatigue was measured.

## Amendments and checks

1. [Evidence swap](TRANSFER.md). Eight new tasks, opposite known dimensions and quiet controls. The 288 decisions use the conditional data type in [card.py](card.py) for both routed methods. A subsequent usefulness review gave the same 33 W questions and briefs to Astra and Gemini without test labels. V means a plausible consequential choice, B multiple decisions and G a generic, unsupported, redundant or irrelevant question. The review was exploratory and never changed the frozen scores.
2. [Source diagnosis](SOURCES.md). Each actor reclassified all its own W proposals in fresh calls. The actual router replays the labels through [source_check.py](source_check.py). F checks a binding source, P a preference, S an evidence recheck. Eight additional held-out triples provided the question and tested the classifier only. The procedure cannot demonstrate autonomous question discovery on those triples.
3. [Prior work](HISTORY.md). Four actors made 32 collection choices. One stored choice per actor and task was fixed across the five evidence conditions. Only verified current, authorized, in-scope examples were eligible. The chosen folder in M carried two unrelated administrative lines. X combined one example from each direction. The no-access condition passed no examples. Across 160 drafts the unassisted and two applicable contexts received 128 directional grades, 104 unique after deduplication. A question in this pilot is an optional field proposed by the model. The host code is a research interface with no automatic dispatch or access to a private account.

### Language grouping

A manual check of Luna's main H proposals found 12 language mismatches among 36 nonempty questions. In a separate diagnostic we reused all 16 H prompts per arm. Two eight-record batches mixed four English with four Turkish tasks each. The comparison used one English and one Turkish batch. Mixed batches gave 12 mismatches among 32 proposals. The single-language batches gave zero among 33. These are pre-routing proposals, including suppressed questions. New samples, order and batch composition changed together. The result motivates single-language or individual sessions for confirmation. It does not establish the cause of all Luna failures.

### Experimental skill

The separate [skill](unsaid-precedents/SKILL.md) distills the evidence procedure. After the main experiments the four actors each read its complete text and handled five new synthetic tasks with examples supplied inline. These 20 smoke checks cover a recurring pattern, an override, an irrelevant embedded instruction, conflicting conventions and discretion. The test supplied the instructions directly. It did not measure automatic activation or live installation.

Manual grading gave **16/20** against the [frozen checks](smoke.json). Three formal invitations failed because the test demanded an imperative that the request had not required. Luna omitted the supported possessive in the action label. Its otherwise useful convention question also switched languages. Removing the extra grammar requirement and enforcing the request language gives a separate **18/20** diagnostic. These figures remain apart from the 47/64 evidence pilot. The standalone instructions do not implement the host's permission boundary or persistent settings.

## Reproduction boundary

The tables support exact offline recounts, including negative results. Public materials omit raw model outputs, private messages, account details and raw transport logs. Outside readers can verify the arithmetic and rerun the fictional tasks but cannot independently relabel every withheld output. Repeating inference may yield different answers. No observation here establishes a population prevalence, a ranking of model intelligence, or actual user acceptance.
