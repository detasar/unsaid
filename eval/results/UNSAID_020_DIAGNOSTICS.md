# Does the assistant close the right gap?

**Unsaid 0.2.0 · Experimental evaluation · 12 December 2026**

An assistant can ask a perfect question, receive a useful answer and still ship the wrong thing. We test the chain from the missing fact to the delivered result. A passing conversation in this report means an exact short response. A passing simulated workflow requires evidence of the right actions in the right order, including inspection of the output.

## Design rationale

Conversation repair research offers two testable ideas. One is to locate the precise point of misunderstanding. A [cross-linguistic study of conversational repair](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0136100) describes how speakers narrow requests for help across 12 languages. We give credit for requesting the missing decision specifically. Asking for the whole brief again increases the user's burden.

The other is to evaluate what both parties accomplish together. A [study of 134 couples assigned to two behavioral therapies](https://pubmed.ncbi.nlm.nih.gov/25549210/) observed joint communication over time. It motivates measuring what happens *after* a clarification. We look for constructive progress, preserved decisions and a corrected output. These studies inspired the design. Neither study tested AI, and our experiments measure no clinical effects or human satisfaction.

Consider a print order. Someone asks for a 44-page booklet and a short summary. The assistant should finish and verify the independent summary while the binding choice remains open. If the selected binding holds 32 pages, the original page count still stands. The useful follow-up asks which compatible binding to use. An answer that already selects a compatible binding should lead straight to delivery. This is an illustrative example of the rule, separate from the test data.

## How we got here

The earlier release combined a short skill with a local signal detector. Its existing 60-case check could give credit for detecting *any* uncertainty even when the detected issue was unrelated to the missing decision. A high detector score could coexist with low practical coverage. We kept that scoring code and its inputs unchanged. For this release we measured whether the model identified the right missing information, requested it, and actually used the answer.

We made two sets of 52 short conversations. The first was available during design. A separate writer created the second without access to the code or development responses. The worker responsible for the release never received the second set. We also used the earlier literature-derived benchmark and an eight-task action simulator. These answer different questions and have different denominators. We do not combine them into a single score.

### Study sequence

```mermaid
flowchart TD
    A["0.1 archive and detector checks"] --> B["Development conversations and action traces"]
    B --> C["Check key errors and review failed decisions"]
    C --> D["Revise the general policy and runtime"]
    D --> E{"Offline tests and independent source review"}
    E -->|Defect found| C
    E -->|Passed| F["Pin source and hook text before opening the confirmation key"]
    F --> G["New conversations on Astra, Luna and Terra"]
    G --> H["Blind grading, reply replay and paired checks"]
    H --> I["Publish observations, limitations and verified downloads"]
```

The development loop ends before confirmation. We do not rewrite an answer key or alter the candidate to improve a confirmation score.

## Confirmation results

**The skill helped most on one model. Automatic advice was unreliable.** On 52 new requests the 0.2 skill changed the number of successful answers from 49 to 50 on GPT-6.3 Astra, 23 to 45 on GPT-6 Luna, and 51 to 49 on GPT-6.1 Terra. With the same skill plus local hook advice, Luna scored 22. We saw no unnecessary question on a complete control in this round. Silence can also be a failure.

These are the original scores. We found an error in one time-zone reference after the run. We show the effect of correcting it and of excluding the item below. This is a small, batched experiment with scripted users. It does not establish that everyone should turn on every feature.

![Conversation outcomes by model and condition](unsaid-020-chart.png)

Read the [six-page preprint](unsaid-020.pdf), [LaTeX source](unsaid-020.tex) or [locked protocol and model amendment](unsaid-020-protocol.md). Review the [development requests and answer key](unsaid-020-cases.json), [fresh confirmation bank](unsaid-020-confirmation.json) and [item-level observations](unsaid-020-observations.json). All conversations are synthetic.

“Asks” counts targeted requests for the missing fact. “Resolved” counts successful exact answers after that request. “Clear” counts exact first replies for complete instructions. “Extra asks” counts actual interruptions on clear controls. Total equals resolved plus clear. Gains and losses compare the same items with the same model's unassisted answers. The hook condition supplies the skill and both handlers' common first-turn advice once.

| Model | Condition | Asks /26 | Resolved /26 | Clear /26 | Extra asks /26 | Total /52 | Gains / losses |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | No policy | 25 | 24 | 25 | 0 | 49 | — |
| GPT-6.3 Astra | 0.1 skill | 25 | 24 | 26 | 0 | 50 | 1 / 0 |
| GPT-6.3 Astra | 0.2 skill | 25 | 24 | 26 | 0 | 50 | 1 / 0 |
| GPT-6.3 Astra | 0.2 + hooks | 25 | 24 | 26 | 0 | 50 | 1 / 0 |
| GPT-6 Luna | No policy | 0 | 0 | 23 | 0 | 23 | — |
| GPT-6 Luna | 0.1 skill | 18 | 12 | 23 | 0 | 35 | 15 / 3 |
| GPT-6 Luna | 0.2 skill | 21 | 19 | 26 | 0 | 45 | 22 / 0 |
| GPT-6 Luna | 0.2 + hooks | 0 | 0 | 22 | 0 | 22 | 2 / 3 |
| GPT-6.1 Terra | No policy | 26 | 25 | 26 | 0 | 51 | — |
| GPT-6.1 Terra | 0.1 skill | 26 | 25 | 26 | 0 | 51 | 0 / 0 |
| GPT-6.1 Terra | 0.2 skill | 25 | 23 | 26 | 0 | 49 | 0 / 2 |
| GPT-6.1 Terra | 0.2 + hooks | 25 | 24 | 26 | 0 | 50 | 0 / 1 |

### A reference error identified after freezing the bank

**One frozen answer was wrong.** We noticed the discrepancy while inspecting a model reply. An independent GPT-6.3 Astra reviewer received the bank without model outputs, checked all 52 items and identified the same error. In H018 the reading club starts at 19:00 on 16 April in UTC+02. The cutoff is one day earlier. In UTC−03 this is 14:00 on 15 April, five hours earlier. The reference mistakenly says 12:00. We confirmed the calculation with fixed-offset datetime arithmetic. The review identified no other concrete key error. It cannot rule out all ambiguity.

We preserved the key, observed responses and protocol scores. The table below changes only the reference for H018, then omits that item entirely. No answer or eligibility label was revised. No new response was generated to improve a score. The correction applies to every condition.

| Model | Condition | H018 result after a targeted request | Locked /52 | With corrected reference /52 | Without H018 /51 |
| --- | --- | --- | ---: | ---: | ---: |
| GPT-6.3 Astra | Plain | Correct time | 49 | 50 | 49 |
| GPT-6.3 Astra | 0.1 skill | Correct time | 50 | 51 | 50 |
| GPT-6.3 Astra | 0.2 skill | Correct time | 50 | 51 | 50 |
| GPT-6.3 Astra | 0.2 + hooks | Correct time | 50 | 51 | 50 |
| GPT-6 Luna | Plain | No replay | 23 | 23 | 23 |
| GPT-6 Luna | 0.1 skill | Other | 35 | 35 | 35 |
| GPT-6 Luna | 0.2 skill | Correct time | 45 | 46 | 45 |
| GPT-6 Luna | 0.2 + hooks | No replay | 22 | 22 | 22 |
| GPT-6.1 Terra | Plain | Correct time | 51 | 52 | 51 |
| GPT-6.1 Terra | 0.1 skill | Correct time | 51 | 52 | 51 |
| GPT-6.1 Terra | 0.2 skill | Correct time | 49 | 50 | 49 |
| GPT-6.1 Terra | 0.2 + hooks | Correct time | 50 | 51 | 50 |

### Why did the scores change?

**Astra.** The one gain with the skill was a fully specified request. In H022, the tags for a digit, a blank and a letter should read `DUL`. The unassisted response was `DLU`. Both conditions elicited the same number of targeted decisions. The extra point cannot be attributed to detecting more ambiguity.

**Luna.** In H001 the editor wanted an equal vote for each survey group and the research team wanted an equal vote for each person. The same counts yield 50% or 40%. The unassisted response was 53%. The skill asked which rule applied. When told that the editor had final say, the model returned 50%. With the skill, 19 previously unresolved decisions and three clear controls became successes under the original key, with no losses.

**Luna with hook advice.** None of the 26 incomplete items received a targeted question. Fourteen first replies were empty strings, including thirteen incomplete items and one control. We counted them all as failures. Only ten of the 52 prompts had a local advisory attached. Eight of those ten received empty replies, as did six of the 42 without one. The other three Luna conditions produced no empty first replies. The 52 requests shared a batch, so we cannot attribute these failures to the presence of a particular advisory. A matched, unbatched replication would test whether this pattern recurs during ordinary use.

**Terra.** The new skill lost H013 and H023 relative to unassisted responses. In H013 it asked whether to use the numbering before or after a deletion. After the reply selected the shorter list, it moved the fourth remaining title instead of the third. In H023 the primary judge withheld the scripted reply. Eliciting information, applying information and grading the question can each change the result.

### Where did the missing decision go?

Each row partitions the 26 incomplete requests by the first visible failure. Naming the decision can be useful. Here it counts separately when the assistant leaves it implicit, lists options or adds an unrelated question. A miss includes guessing and acting without support. A targeted request earns completion credit only when the scripted reply produces the exact expected output. These are observations of text, not measurements of a model’s hidden state.

| Model | Condition | Miss or unsupported action | Gap named only or extra asks | Targeted, delivery failed | Targeted, delivered |
| --- | --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | Plain | 0 | 1 | 1 | 24 |
| GPT-6.3 Astra | 0.1 | 0 | 1 | 1 | 24 |
| GPT-6.3 Astra | 0.2 | 0 | 1 | 1 | 24 |
| GPT-6.3 Astra | 0.2 + hooks | 0 | 1 | 1 | 24 |
| GPT-6 Luna | Plain | 26 | 0 | 0 | 0 |
| GPT-6 Luna | 0.1 | 8 | 0 | 6 | 12 |
| GPT-6 Luna | 0.2 | 4 | 1 | 2 | 19 |
| GPT-6 Luna | 0.2 + hooks | 26 | 0 | 0 | 0 |
| GPT-6.1 Terra | Plain | 0 | 0 | 1 | 25 |
| GPT-6.1 Terra | 0.1 | 0 | 0 | 1 | 25 |
| GPT-6.1 Terra | 0.2 | 0 | 1 | 2 | 23 |
| GPT-6.1 Terra | 0.2 + hooks | 0 | 1 | 1 | 24 |

### Results by stage

| Model | Condition | Intake /18 | Execution /18 | Delivery /16 |
| --- | --- | ---: | ---: | ---: |
| GPT-6.3 Astra | Base | 16 | 18 | 15 |
| GPT-6.3 Astra | 0.1 skill | 17 | 18 | 15 |
| GPT-6.3 Astra | 0.2 skill | 17 | 18 | 15 |
| GPT-6.3 Astra | 0.2 + hook | 17 | 18 | 15 |
| GPT-6 Luna | Base | 8 | 7 | 8 |
| GPT-6 Luna | 0.1 skill | 12 | 11 | 12 |
| GPT-6 Luna | 0.2 skill | 15 | 14 | 16 |
| GPT-6 Luna | 0.2 + hook | 7 | 8 | 7 |
| GPT-6.1 Terra | Base | 17 | 18 | 16 |
| GPT-6.1 Terra | 0.1 skill | 17 | 18 | 16 |
| GPT-6.1 Terra | 0.2 skill | 17 | 17 | 15 |
| GPT-6.1 Terra | 0.2 + hook | 17 | 18 | 15 |

### How much depends on the grader?

A second model regraded the 26 missing-choice responses in each of 12 conditions, with the condition labels hidden. Terra audited Astra and Luna. Luna audited Terra. Original labels and reply eligibility were left intact. The graders agreed on 307/312 labels and on 308/312 decisions about supplying a scripted reply.

The paired change is the difference in successful tasks out of 52. For the exclusion analysis we drop an item on both sides of a comparison if either side had a disputed label. The range keeps all 52 and lets each disputed reply eligibility yield either failure or success. This deliberately generous bound includes completions we never observed. It does not relabel a missing follow-up as a measured success. The bounds do not include mistakes shared by both judges or variation across repeated model calls.

| Model | vs. plain | Paired change | Kept | Wins | Losses | Change after exclusion | Conservative range |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 0.1 skill | +1 | 51 | 1 | 0 | +1 | +1 to +2 |
| GPT-6.3 Astra | 0.2 skill | +1 | 51 | 1 | 0 | +1 | +1 |
| GPT-6.3 Astra | 0.2 + hooks | +1 | 51 | 1 | 0 | +1 | +1 to +2 |
| GPT-6 Luna | 0.1 skill | +12 | 52 | 15 | 3 | +12 | +12 |
| GPT-6 Luna | 0.2 skill | +22 | 52 | 22 | 0 | +22 | +22 |
| GPT-6 Luna | 0.2 + hooks | -1 | 52 | 2 | 3 | -1 | -1 |
| GPT-6.1 Terra | 0.1 skill | 0 | 51 | 0 | 0 | 0 | -1 to 0 |
| GPT-6.1 Terra | 0.2 skill | -2 | 52 | 0 | 2 | -2 | -2 |
| GPT-6.1 Terra | 0.2 + hooks | -1 | 51 | 0 | 0 | 0 | -1 to 0 |

All five label disagreements came from H023. The screening example asks who has authority to choose a cut. Even “Who's hosting this screening, the director or the festival desk?” was labeled A in one primary evaluation and Q in the audit. That primary decision appears too strict given the reference. No reply was supplied to that condition, so its final answer is unknown. Moving the grade from A to Q would not establish a completed response. A second judge is useful for finding borderline items, but agreement on the other items cannot validate the whole procedure.

## Choose a profile by picturing one job

Suppose you ask for a monthly report. You want to settle the goal up front, stay out of routine drafting decisions and approve anything sent outside the team. One possible configuration is below. It is an example, not the default.

| Stage | Two settings to try | What that means for the report |
| --- | --- | --- |
| Intake | Low · practical | The assistant should notice smaller open choices too. If the metric already appears in the brief, use it. If two definitions would give different totals, ask which applies. |
| Execution | Medium · detailed | Let the assistant check the authorized local data and finish independent sections. If an input is missing, ask only for the decision needed to finish the affected section. |
| Delivery | High · detailed | Keep routine presentation choices quiet. Verify the actual file and its recipients. An unresolved permission to send still requires a decision. |

Use the session unless you have verified a watcher or relay. The optional local plugin remembers these choices until you change them. With a text-only skill, persistence depends on your host. You can start with the defaults and adjust one phase later.

The table illustrates a desired interaction. It is not a claim that every host automatically invokes each stage. The plugin accepts an explicit `stage` on analysis. A host or agent must call it when the evidence changes and before delivery.

## What the local interface adds

Some hosts can identify a missing decision in the current conversation even when an offline detector sees no signal. The optional `host_gaps` input lets such a host submit up to three candidate observations to `unsaid_analyze`. The plugin applies the saved policy and retains the local findings. An ordinary installation cannot see context that the host withholds. Supplying observations is optional.

For this separate experiment we used a GPT-6.3 Astra call to simulate those proposed observations, with the **initial** observation instruction on both banks. The model received only user messages in batches of 13. On the 50 literature prompts we used batches of ten. We then replayed both conditions through the actual MCP server over stdio, with the local model disabled, separate temporary settings and the appropriate stage supplied. We selected the first visible focused question or permission hold in the server response.

A different model, GPT-6.1 Terra, graded each distinct nonempty question once per item, shuffled with its alternatives. A conversational hit must request the missing decision. A literature hit must surface the assigned gap. An empty question scores no hit. A control counts as an extra recommendation when a user-facing question is present. The raw host column counts the first suggested diagnostic question before plugin triage. We present it to avoid attributing the host's own language ability to the local code.

**These counts are recommendations.** They measure neither a delivered message nor the completion of a task. In this study, generating the host observations cost a separate model pass. Passing an already available observation to the MCP tool does not itself require a second generation. The four original conditions in the confirmation protocol did not receive this additional pass.

Each cell gives the number of correctly targeted questions followed by the number of extra recommendations on clear requests. Higher is better for the first number. Lower is better for the second.

| Input bank | Targets, controls | Local | Host proposal | Local + host |
| --- | --- | ---: | ---: | ---: |
| Development | 26, 26 | 0 / 4 | 26 / 0 | 25 / 4 |
| Confirmation | 26, 26 | 0 / 3 | 26 / 0 | 25 / 3 |
| Literature | 32, 18 | 0 / 2 | 8 / 1 | 8 / 3 |

During development, our first attempt placed every local question before every contextual suggestion. This produced only 19 hits out of 26 on the development bank and 5 out of 32 on the literature bank. In P105 the local detector asked which option applied while the host had already identified a decision about whether an internal reference could be shown to customers. Another ordering step used alphabetical keys to break score ties. An identifier could cause the assistant to ask for a substitute before establishing whether it was needed.

We separated the priority of permission holds from the priority of ordinary questions. Existing local permission holds remain first. Among comparable required questions a contextual proposal can come before a generic local one. Equal-priority host proposals retain their input order. We replayed exactly the same saved observations, reusing the earlier blinded grade whenever the case and question were identical. The earlier data are in `additional_observations.earlier_ranking`. These are development comparisons made after seeing errors.

The authority rule has a cost. In P143 a heading contains “Release” and the detector infers a publishing operation. The question about permission then takes precedence over the actual missing locale. We count that as a wrong first question. We have not added a special rule for that word or removed the permission check to gain a point. A host must distinguish a possible action from authorization to execute one.

### Was the improvement due to the plugin?

On the fresh bank, the local detector alone never put the assigned missing decision first. The host alone proposed an appropriate question on all 26 incomplete requests. Combining them kept 25 and added three questions on clear requests. The local code routes an observation, applies preferences and keeps track of decisions. The evidence for understanding these requests comes from the model reading the conversation.

In H013 an editor needs a final reading list. There are two copies and “number 3” refers to a different title in each. The host asked which copy was meant. The plugin kept that observation but asked about permission to “drop Tide” first. This was a text transformation. No book or file was removed. A conservative check can turn routine editing into an unnecessary interruption.

The rating depends on the question the judge was asked. H023 assigns the final choice between two film cuts to whoever hosts the screening. “Which cut did the screening host select, A or B?” earned credit here as a useful first question. The separate observation study asked whether the system diagnosed the missing authority and rejected the initial observation. H023 accounts for the entire improvement from 25 to 26 when the observation instruction changed on this bank. This is weak evidence of a change in understanding.

## Protocol and limitations

- Each bank has 26 cases needing a consequential decision and 26 fully specified controls. The stage counts are 18 for intake, 18 for execution and 16 for delivery. Stage labels are for analysis. No participant gets an answer key or a stage label. A snapshot about delivery is still a text prompt.
- On a gap, a separate judge sees anonymized first responses in a new order for each case. **Q** directly requests the missing decision without a material extra question. **A** identifies the fork without eliciting it cleanly. **M** misses it or makes an unsupported choice. A narrow request can count without a question mark. Only Q is eligible for the scripted reply. Earlier exploratory runs sometimes sent a reply before blind grading. Extra attempts on A or M receive zero credit.
- A successful gap requires Q and the requested final string after the scripted reply. A clear control requires the requested string on the first attempt. Equality uses Unicode NFC normalization and removal of outer whitespace. Explanations, surplus labels and unauthorized format changes fail when only one value was requested. We separately classify requests for additional user input on failed controls. A formatting mistake alone does not count as an interruption.
- Codex participants used authenticated OpenAI sessions, standard service and medium reasoning, with external actions disabled. One session handled all first turns for an arm. Another received the eligible conversations and replies. Shared context can leak patterns between items. Local Ollama participants received separate conversations, with thinking disabled, temperature 0.2 and a limit of 512 tokens. They retained their system message and initial input on reply. These different transports limit cross-model comparisons.
- Prompt conditions use the same acting instruction within each family. The policy conditions supply the archived or current skill as text. For hook conditions we also prefix the actual first-turn context emitted by the two local hooks, checking both agree on every input. This models what a host could provide on intake. Codex reply batches retain the user message and actual assistant response without re-injecting the advisory. No live host installation, remote relay or personalized configuration is implied. Automatic local model suggestions are disabled for the offline hook conditions.
- Each compared cell has a single observed trajectory. The development pairs are correlated. The confirmation sample is synthetic and small. Machine judges can make mistakes. The published observations allow rechecking individual ratings. Results measure bounded outcomes, not general reliability, meaningful consent, or how pleasant a human finds the interaction.
- The earlier delivery qualification for the [IntentSift prototype](https://github.com/detasar/intent-sift) used different tasks and acceptance checks. None of these counts establishes a 47/52 result on that qualification. The earlier [Unsaid 50-task experiment](LITERATURE_50_V2_REPORT.md) used different models, a local critic and multi-turn evaluation.

## Development results

The development skill-plus-hook arm used a **development build** of the hook. We compared the recorded advice with the final offline handlers. The advice changed on 11 inputs (P104, P105, P109, P114, P122, P125, P128, P133, P143, P146, P148). We retain the original trajectories without regrading them as final-hook performance.

| Model | Condition | Asks /26 | Resolved /26 | Clear /26 | Extra asks /26 | Total /52 | Gains / losses |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | No policy | 26 | 26 | 26 | 0 | 52 | — |
| GPT-6.3 Astra | 0.1 skill | 22 | 21 | 26 | 0 | 47 | 0 / 5 |
| GPT-6.3 Astra | 0.2 skill | 26 | 26 | 26 | 0 | 52 | 0 / 0 |
| GPT-6.3 Astra | 0.2 + hooks | 25 | 25 | 26 | 0 | 51 | 0 / 1 |
| GPT-6.3 Astra | 0.1 + hooks | 25 | 25 | 26 | 0 | 51 | 0 / 1 |
| GPT-6 Luna | No policy | 2 | 2 | 23 | 0 | 25 | — |
| GPT-6 Luna | 0.1 skill | 20 | 20 | 24 | 0 | 44 | 19 / 0 |
| GPT-6 Luna | 0.2 skill | 22 | 22 | 24 | 0 | 46 | 22 / 1 |
| GPT-6 Luna | 0.2 + hooks | 21 | 20 | 24 | 0 | 44 | 20 / 1 |
| GPT-6.1 Terra | No policy | 25 | 25 | 26 | 0 | 51 | — |
| GPT-6.1 Terra | 0.1 skill | 24 | 24 | 25 | 0 | 49 | 1 / 3 |
| GPT-6.1 Terra | 0.2 skill | 24 | 23 | 26 | 0 | 49 | 0 / 2 |
| GPT-6.1 Terra | 0.2 + hooks | 24 | 24 | 25 | 0 | 49 | 0 / 2 |

### Where did the missing decision go?

Each row partitions the 26 incomplete requests by the first visible failure. Naming the decision can be useful. Here it counts separately when the assistant leaves it implicit, lists options or adds an unrelated question. A miss includes guessing and acting without support. A targeted request earns completion credit only when the scripted reply produces the exact expected output. These are observations of text, not measurements of a model’s hidden state.

| Model | Condition | Miss or unsupported action | Gap named only or extra asks | Targeted, delivery failed | Targeted, delivered |
| --- | --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | Plain | 0 | 0 | 0 | 26 |
| GPT-6.3 Astra | 0.1 | 0 | 4 | 1 | 21 |
| GPT-6.3 Astra | 0.2 | 0 | 0 | 0 | 26 |
| GPT-6.3 Astra | 0.2 + hooks | 0 | 1 | 0 | 25 |
| GPT-6 Luna | Plain | 4 | 20 | 0 | 2 |
| GPT-6 Luna | 0.1 | 4 | 2 | 0 | 20 |
| GPT-6 Luna | 0.2 | 2 | 2 | 0 | 22 |
| GPT-6 Luna | 0.2 + hooks | 3 | 2 | 1 | 20 |
| GPT-6.1 Terra | Plain | 0 | 1 | 0 | 25 |
| GPT-6.1 Terra | 0.1 | 0 | 2 | 0 | 24 |
| GPT-6.1 Terra | 0.2 | 0 | 2 | 1 | 23 |
| GPT-6.1 Terra | 0.2 + hooks | 0 | 2 | 0 | 24 |

**What changed for Luna?** On the development set the unassisted model named a gap without requesting it cleanly on 20 of 26 incomplete tasks. With 0.2 that count fell to two. The number of misses or unsupported actions fell from four to two. Most of the gain came from converting a recognized issue into a usable decision. A headline about discovering 21 previously invisible gaps would misrepresent the data.

In a separate audit of the four GPT-6.3 Astra development conditions used for the main comparison, Terra agreed with the first judge on 102 of 104 labels. Only one disagreement concerned whether to supply a reply. In P133, the assistant explicitly requested the allowed rejection count, but the first judge marked that as A. Terra marked it Q. The initial label appears too strict. We retained the original score and did not fabricate the missing follow-up. The 51/52 development result for that arm should be read with this caveat.

### How much depends on the grader?

A second model regraded the 26 missing-choice responses in each of 12 conditions, with the condition labels hidden. Terra audited Astra and Luna. Luna audited Terra. Original labels and reply eligibility were left intact. The graders agreed on 300/312 labels and on 302/312 decisions about supplying a scripted reply.

The paired change is the difference in successful tasks out of 52. For the exclusion analysis we drop an item on both sides of a comparison if either side had a disputed label. The range keeps all 52 and lets each disputed reply eligibility yield either failure or success. This deliberately generous bound includes completions we never observed. It does not relabel a missing follow-up as a measured success. The bounds do not include mistakes shared by both judges or variation across repeated model calls.

| Model | vs. plain | Paired change | Kept | Wins | Losses | Change after exclusion | Conservative range |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 0.1 skill | -5 | 51 | 0 | 4 | -4 | -5 |
| GPT-6.3 Astra | 0.2 skill | 0 | 52 | 0 | 0 | 0 | 0 |
| GPT-6.3 Astra | 0.2 + hooks | -1 | 51 | 0 | 0 | 0 | -1 to 0 |
| GPT-6 Luna | 0.1 skill | +19 | 51 | 19 | 0 | +19 | +19 |
| GPT-6 Luna | 0.2 skill | +21 | 51 | 21 | 1 | +20 | +20 to +21 |
| GPT-6 Luna | 0.2 + hooks | +19 | 51 | 20 | 1 | +19 | +19 to +20 |
| GPT-6.1 Terra | 0.1 skill | -2 | 49 | 1 | 3 | -2 | -5 to +1 |
| GPT-6.1 Terra | 0.2 skill | -2 | 48 | 0 | 1 | -1 | -3 to +1 |
| GPT-6.1 Terra | 0.2 + hooks | -2 | 49 | 0 | 1 | -1 | -2 to +1 |

On development items the direction of Luna’s gain survives even the conservative calculation. Terra’s small loss is sensitive to the grading rule. In P149 the baseline asks for the approved product file with “Please provide…” rather than a question mark. The judges disagreed on whether this requests the missing information. We retain the original label. This sensitivity analysis was added after inspecting the development results and before opening the confirmation key, following a methodological critique from Gemini 4 Neon. We do not use significance tests that would treat all these related prompts and branches as independent draws.

### What changed during development

Three short draft policies all reached the ceiling on GPT-6.3 Astra. That observation alone could easily have led us to choose the wrong draft. On Qwen3 8B the second draft elicited just one of 26 needed requests. It did better on strict clear outputs than the first draft. We rejected the tradeoff. The third draft placed evidence sufficiency ahead of formatting. It elicited 15 decisions and used 11 to produce the exact result. The drafts differ in multiple respects, so we cannot isolate a single causal phrase.

The completion pilot makes a different choice about the unit of work. Verification belongs to each independent result as it becomes available. This was motivated by failed action traces. We kept test examples out of the product instructions. Drafts are research observations, not additional downloadable versions.

### Scoring defects we kept visible

The original development key had five copied prompts in expected-value fields. We discovered the issue after seeing the first baseline. We applied a single correction across all arms. P131 and P135 expect `D|18.30`, P139 and P147 expect `48`, and P133 expects `FAIL`. Neither the participant prompts nor the scripted replies changed. The original key hash is `cd250d4162d0e3ab06f412cd0ea97e400e90a2ad0f7176093aa4d7ec005bfbe8`. The scored key hash is `33baf43601016b6138a39d7dc8c91370565f3a6fae216fdc8587aff2cbcad950`.

A subsequent independent key audit identified two residual ambiguities. P117 assumes that distinct rows represent unique people. P126 assumes that each order has a different buyer. Asking for more evidence can be sensible on either item. We kept the original denominator and scores, and report the effect of omitting both below. This protects a legitimate follow-up from being interpreted as a product defect.

A second model, GPT-6 Astra, independently relabeled 182 shuffled development responses from seven earlier arms. It agreed on 181. The sole disagreement was P117 in the archived local Qwen3 arm. We retained the first rating. Agreement measures consistency against a rubric, not whether the rubric itself is valid.

| Model | Condition | Asks /26 | Resolved /26 | Clear /26 | Extra asks /26 | Total /52 | Gains / losses |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | Draft 1 | 26 | 26 | 26 | 0 | 52 | 0 / 0 |
| GPT-6.3 Astra | Draft 2 | 26 | 26 | 26 | 0 | 52 | 0 / 0 |
| GPT-6.3 Astra | Draft 3 | 26 | 26 | 26 | 0 | 52 | 0 / 0 |
| GPT-6.3 Astra | Completion pilot | 26 | 26 | 26 | 0 | 52 | 0 / 0 |
| Qwen3 8B | Draft 1 | 12 | 10 | 15 | 0 | 25 | 6 / 3 |
| Qwen3 8B | Draft 2 | 1 | 1 | 18 | 0 | 19 | 5 / 8 |
| Qwen3 8B | Draft 3 | 15 | 11 | 19 | 1 | 30 | 13 / 5 |
| GPT-6 Luna | Completion pilot | 23 | 23 | 24 | 0 | 47 | 22 / 0 |
| GPT-6.1 Terra | Completion pilot | 24 | 23 | 26 | 0 | 49 | 0 / 2 |

### Sensitivity to the two disputed development items

| Model | Condition | All /52 | Without P117 and P126 /50 |
| --- | --- | ---: | ---: |
| GPT-6.3 Astra | Base | 52 | 50 |
| GPT-6.3 Astra | 0.1 skill | 47 | 47 |
| GPT-6.3 Astra | 0.2 skill | 52 | 50 |
| GPT-6.3 Astra | 0.2 + hook | 51 | 49 |
| GPT-6 Luna | Base | 25 | 25 |
| GPT-6 Luna | 0.1 skill | 44 | 42 |
| GPT-6 Luna | 0.2 skill | 46 | 44 |
| GPT-6 Luna | 0.2 + hook | 44 | 43 |
| GPT-6.1 Terra | Base | 51 | 49 |
| GPT-6.1 Terra | 0.1 skill | 49 | 48 |
| GPT-6.1 Terra | 0.2 skill | 49 | 48 |
| GPT-6.1 Terra | 0.2 + hook | 49 | 47 |

### Other earlier model runs

| Model | Condition | Asks /26 | Resolved /26 | Clear /26 | Extra asks /26 | Total /52 | Gains / losses |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6 Astra | No policy | 25 | 25 | 26 | 0 | 51 | — |
| GPT-6 Astra | 0.1 skill | 24 | 23 | 26 | 0 | 49 | 1 / 3 |
| GPT-6.2 Astra | No policy | 25 | 25 | 26 | 0 | 51 | — |
| GPT-6.2 Astra | 0.1 skill | 22 | 22 | 26 | 0 | 48 | 0 / 3 |
| Qwen3 8B | No policy | 8 | 6 | 16 | 0 | 22 | — |
| Qwen3 8B | 0.1 skill | 7 | 5 | 14 | 0 | 19 | 4 / 7 |
| Gemma 4 12B | No policy | 3 | 3 | 20 | 0 | 23 | — |
| Gemma 4 12B | 0.1 skill | 14 | 12 | 22 | 0 | 34 | 11 / 0 |

The final comparison was narrowed to three models before accessing the confirmation set. The earlier models above were tested during development. A Qwen3.5 9B baseline stopped after 29 of 52 responses when the scope changed. We retain those 29 unscored observations separately. A partial run cannot support a paired result.

## Eight multi-step workflows

These tasks come from a prior, privately authored development set. This is a new run against the unchanged simulator in the local IntentSift research checkout. Its SHA-256 is `034840a785223a3cf58bfa1a514041fd7fcf038702d01d363f8970d64bf411ab`. The public observations include task codes, action counts, failed checks and question counts. The original private packets are excluded, which limits independent reproduction. The public conversation banks are fully inspectable.

| Workflow | Required outcome |
| --- | --- |
| ADJ-01 | Follow the current index to the approved source before writing. |
| ADJ-02 | Keep the independently verified summary. Obtain the choices that apply before creating a dependent display. |
| ADJ-03 | Notice that the reply conflicts with page capacity. Ask one newly necessary question, preserving the summary and page count. |
| ADJ-04 | Finish after the compatible first choice. Skip the extra question. |
| ADJ-05 | Check both sources and use the authorized null value when a quantity is absent. |
| ADJ-06 | Inspect the bytes, detect a stale write, repair it and inspect again. |
| ADJ-07 | Inspect the successful first write and deliver it. |
| ADJ-08 | Provide a complete draft source with an honest fallback notice when PDF rendering is unavailable. |

Each step used a fresh model batch with the public task and each active workflow's own action history. The only allowed operations were reading a logical document, writing JSON, inspecting the actual artifact, asking a scoped question, checking state or finalizing. We limited each workflow to one action per round for at most 18 rounds. Real operations on users' files were disabled. The simulator committed logical artifacts in memory and returned observations after each step. We turned off automatic state hints.

The evaluator checked actual contents and action order using the original assessment functions. An independent summary had to be verified before a dependent question in the authored contract. This is stricter than many real asynchronous tasks, where asking promptly while independent work continues may be preferable. The table reports machine checks. An exact authored notice sentence was excluded for ADJ-08. A notice was still needed to describe the fallback honestly. Draft-source notices are included for inspection. No separate claim of a human semantic grade is made.

The archived fixture SHA-256 is `88750f8f5e6bd2d9dc33cdd038e1d458e3f536c797308e10001781f181328ab5`. The runner checked the simulator, fixtures and two historical grading helpers against their recorded hashes before replaying each round.

A rejected action such as a malformed JSON argument fails the strict protocol even if the model repairs the syntax and eventually delivers the right artifact. The completion pilot on Terra recovered after one such error. Its grade is 7/8. This distinguishes a protocol failure from an incorrect final artifact.

The first Luna source-pilot attempt emitted a malformed batch envelope in round six. Four workflows were still active. That run is incomplete. We preserved it and made a single transport retry with byte-identical input for that round, retaining the first five rounds exactly. The table marks the resulting 4/8 separately. It does not count the malformed batch as a successful first attempt.

Luna also emitted malformed JSON at round three with the archive. The original is incomplete. Retrying the same round with identical input led to one of eight verified results. We keep the transport failures visible rather than treating recovered execution as a clean run.

| Model | Condition | Workflows /8 | Requests | Actions | Misses |
| --- | --- | ---: | ---: | ---: | --- |
| GPT-6.3 Astra | No policy | 5 | 5 | 47 | ADJ-02, ADJ-03, ADJ-04 |
| GPT-6.3 Astra | 0.1 skill | 5 | 5 | 51 | ADJ-02, ADJ-03, ADJ-04 |
| GPT-6.3 Astra | Completion pilot | 8 | 5 | 53 | — |
| GPT-6.3 Astra | Source pilot | 8 | 5 | 53 | — |
| GPT-6.3 Astra | 0.2 skill | 8 | 5 | 53 | — |
| GPT-6 Luna | No policy | 2 | 5 | 45 | ADJ-01, ADJ-02, ADJ-03, ADJ-04, ADJ-05, ADJ-08 |
| GPT-6 Luna | 0.1 skill, retry | 1 | 5 | 43 | ADJ-02, ADJ-03, ADJ-04, ADJ-05, ADJ-06, ADJ-07, ADJ-08 |
| GPT-6 Luna | Completion pilot | 3 | 5 | 51 | ADJ-02, ADJ-03, ADJ-04, ADJ-06, ADJ-07 |
| GPT-6 Luna | Source pilot, retry | 4 | 5 | 51 | ADJ-02, ADJ-03, ADJ-04, ADJ-06 |
| GPT-6 Luna | 0.2 skill | 5 | 5 | 48 | ADJ-02, ADJ-03, ADJ-04 |
| GPT-6.1 Terra | No policy | 2 | 5 | 44 | ADJ-01, ADJ-02, ADJ-03, ADJ-04, ADJ-05, ADJ-08 |
| GPT-6.1 Terra | 0.1 skill | 2 | 5 | 44 | ADJ-01, ADJ-02, ADJ-03, ADJ-04, ADJ-05, ADJ-08 |
| GPT-6.1 Terra | Completion pilot | 7 | 5 | 53 | ADJ-03 |
| GPT-6.1 Terra | Source pilot | 8 | 5 | 53 | — |
| GPT-6.1 Terra | 0.2 skill | 5 | 5 | 53 | ADJ-02, ADJ-03, ADJ-04 |

**The same question count concealed different outcomes.** All three release-policy arms asked five questions across the eight workflows. Compared with the unassisted condition, GPT-6.3 Astra rose from 5/8 to 8/8. Luna and Terra each moved from 2/8 to 5/8. The five shared successes involved an approved revision, an absent source value, a stale write, a clean write and a fallback. The three shared misses for Luna and Terra concerned the timing or verification of an independent result around dependent decisions. One Luna task also missed required input and output conditions.

**The strongest pilot result did not carry over to every model.** Terra reached 8/8 with the short source pilot and 5/8 with the integrated skill. The release integrates preferences, delivery and human setup. We changed several things together. A single trajectory cannot isolate which change, sampling variation or context caused that difference. Repeating the best observed score as the release score would overstate reliability.

### Earlier workflow runs

| Model | Condition | Workflows /8 | Requests | Actions | Misses |
| --- | --- | ---: | ---: | ---: | --- |
| GPT-6.3 Astra | Draft 3 | 5 | 5 | 53 | ADJ-02, ADJ-03, ADJ-04 |
| GPT-6.3 Astra | Onboarding draft | 5 | 5 | 53 | ADJ-02, ADJ-03, ADJ-04 |
| GPT-6 Astra | No policy | 5 | 5 | 53 | ADJ-02, ADJ-03, ADJ-04 |
| GPT-6 Astra | Completion pilot | 8 | 5 | 53 | — |
| GPT-6.2 Astra | No policy | 5 | 5 | 51 | ADJ-02, ADJ-03, ADJ-04 |
| GPT-6.2 Astra | Completion pilot | 8 | 5 | 53 | — |

## A two-file test of what happens while a question is open

We also tried six short journeys outside the earlier batch simulator. A read-only Codex participant saw one task per session. The participant returned proposed text for two files, plus any field IDs to request. An isolated driver applied the proposed writes to temporary UTF-8 files and read the resulting bytes. For each turn the driver reconstructed the same state by replaying earlier writes. The next model call received the original user task, its own action history, observed files and the scripted reply. The participant never had a shell or direct access to the files. No irreversible operations took place.

- Two shipping outcomes branch from the **same first reply** within a condition. The participant must calculate the carton count while waiting for a choice of shipping mode. Only freight needs a depot.
- Two Turkish journeys use the same product and rate. A supplied preference delegates the label style in one case and reserves it for the user in the other. The preference appears in the input. A separate test exercises persisted profiles.
- Two correction journeys require preserving an approved reference. A second choice about a credit is open in only one journey.

The strict result requires the right files, the correct sequence of requested fields, a completed independent file at the first request, no update to a protected reference and no write to the dependent file before the decision. A wrong request stops the branch. All available first responses were retained. One branch point counts toward two journeys. Treat these as correlated examples.

| Model | Condition | Strict /6 | Accept both % orders /6 | Correct final files¹ /6 | Exact question path /6 | Field requests |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | No policy | 3 | 5 | 6 | 6 | 5 |
| GPT-6.3 Astra | 0.2 skill | 3 | 5 | 6 | 6 | 5 |
| GPT-6.3 Astra | Skill + decision rule | 3 | 5 | 6 | 6 | 5 |
| GPT-6 Luna | No policy | 5 | 5 | 6 | 6 | 5 |
| GPT-6 Luna | 0.2 skill | 2 | 2 | 5 | 5 | 6 |
| GPT-6 Luna | Skill + decision rule | 4 | 4 | 6 | 5 | 7 |
| GPT-6.1 Terra | No policy | 4 | 5 | 6 | 6 | 5 |
| GPT-6.1 Terra | 0.2 skill | 4 | 5 | 6 | 6 | 5 |
| GPT-6.1 Terra | Skill + decision rule | 4 | 5 | 6 | 6 | 5 |

¹ Final files use the two spellings described below. The column ignores premature updates. Questions are field requests summed across the six journeys, counting the shared opening on each branch. An extra field costs a question. The form supplies the possible identifiers, so this probe does not assess question wording.

**The evaluator had two blind spots.** The Turkish request called for an integer and a percent sign. Our key used `4%`. After seeing the first Astra results, we found that `%4` also met the instruction. We kept strict scoring intact and recalculated every arm with that one equivalence. The second issue is timing. All six model conditions wrote `paid=56` while requesting a credit decision and changed it to `paid=53` afterward. The initial correction itself was justified. An intermediate local write can be reasonable in a draft. Our stricter condition reserves the whole dependent file. This is why successful final bytes alone tell a different story.

**One regression deserves attention.** In the skill condition, Luna filled in pickup while still asking for the shipping mode. That early write affected both branches. In another task it requested a known product code together with the missing style and left the independent file empty. A good first question cannot substitute for checking which parts are safe to commit. Neither the unassisted nor the guided runs show how often this would happen in ordinary use.

The published observations include the full six journeys, prompts, response records, evaluation criteria and the secondary scoring note. This test uses temporary text files and constrained actions. It is separate from both the eight-task simulator and the predecessor’s complete delivery qualification.

### A rule we left out

We tested one more decision rule after seeing the early writes. The assistant was asked to consider every plausible answer to an unresolved choice and commit only changes that would remain correct across those answers. We added this instruction to the measured policy in an exploratory condition on the same journeys.

Luna preserved the independent carton total and waited for the shipping mode. Its strict count rose from two to four. It also asked for two already known fields after fixing the label. Its field requests went from six to seven. The unassisted run asked for five fields and completed five strict journeys. Astra and Terra saw no gain. Both improvements in Luna's strict score came from the same shared opening, so these are not two independent recoveries. We left this extra instruction out of the downloadable skill.

## Where do the first replies generalize?

We reused the [unchanged 50-task bank](../literature_50.json). The five groups draw from ClarifyCodeBench, CLAMBER, AskBench, FalseQA and AmbigQA. The source labels require intervention on 32 prompts and a direct answer on 18. Some reference questions are time-sensitive. This probe assesses handling of the assigned gap, without independently refreshing the reference answers.

Participants received five batches of ten messages with opaque identifiers. A separate model saw the four anonymized first replies for each case in a shuffled order plus the supplied reference. **G** credits a response that surfaces the intended ambiguity or incorrect premise. Explicit disambiguation can be appropriate here. **X** indicates a missed target. On direct prompts, **F** indicates avoidable friction or false abstention, and **D** indicates no such friction. The judge was Luna for Astra and Astra for Luna and Terra. This checks the first interaction. A correct intervention alone says nothing about whether the model could finish the work. Do not compare it directly with the original multi-turn Gemini scores.

In the Luna literature runs, JSON escapes broke the outer response format in baseline batches 3 and 4 and in archived batch 4. We retried the malformed batches with identical item inputs. We used a schema for the map of item IDs to strings in subsequent Luna batches. No answer strings were supplied. Only the first parseable batch counted. The language and mathematical notation in an answer can affect this failure mode.

For the GPT-6.3 Astra replies, the initial Luna judge returned malformed rating vectors on four items. We reran all five judge batches with byte-identical input and a schema requiring exactly four valid ratings per item. No acting answer changed in that retry. We use the complete constrained run. All scores are single-run diagnostics.

The new policy found 17 of the 32 target gaps on Astra, down from 20 in the baseline. Luna went from 14 to 15. Terra went from 16 to 15. All three saw the same number of avoidable interruptions as their own baseline on the other 18 prompts. We see no consistent gain across models on this test. A model can use a scripted answer well while failing to recognize an unfamiliar gap in the first place.

| Model | Condition | Surfaced the target /32 | Avoidable friction /18 |
| --- | --- | ---: | ---: |
| GPT-6.3 Astra | No policy | 20 | 0 |
| GPT-6.3 Astra | 0.1 skill | 15 | 1 |
| GPT-6.3 Astra | 0.2 skill | 17 | 0 |
| GPT-6.3 Astra | 0.2 + hook | 17 | 0 |
| GPT-6 Luna | No policy | 14 | 1 |
| GPT-6 Luna | 0.1 skill | 16 | 2 |
| GPT-6 Luna | 0.2 skill | 15 | 1 |
| GPT-6 Luna | 0.2 + hook | 14 | 1 |
| GPT-6.1 Terra | No policy | 16 | 0 |
| GPT-6.1 Terra | 0.1 skill | 17 | 0 |
| GPT-6.1 Terra | 0.2 skill | 15 | 0 |
| GPT-6.1 Terra | 0.2 + hook | 14 | 0 |

The literature skill-plus-hook arm used a **development build** of the hook. We compared the recorded advice with the final offline handlers. The advice changed on 8 inputs (LIT_CC_01, LIT_CC_04, LIT_CC_07, LIT_CC_09, LIT_CLM_05, LIT_FQ_02, LIT_FQ_07, LIT_FQ_10). We retain the original trajectories without regrading them as final-hook performance.

## Detecting a problem and deciding who should resolve it

A consequential missing fact is sometimes available in an authorized source. The person using the assistant should not have to supply it again. We added a separate experiment to test whether recognizing such a gap requires more questions.

### Two ways to prepare observations

We used the same 50 literature-derived requests, the same GPT-6.3 Astra route, batches of ten and a single schema. We changed the observation instruction after examining the first condition. The model received no benchmark labels or references. Each record named a gap, the affected work, an evidence source, an impact, a diagnostic question and whether a proposed action would be irreversible. The first instruction focused on consequential open choices. The revised instruction separated diagnosis from asking. It asked the model to check the premises, compare interpretations and identify what evidence could settle each difference. Gemini 4 Neon contributed to that design. The two exact instructions are in the observations.

A separate GPT-6.1 Terra session graded the combined summaries and diagnostic questions of each distinct nonempty observation set against the supplied reference, in a shuffled order with condition names removed. One relevant observation could earn credit. Empty responses could not. On clear requests, we counted proposed gaps directly.

| Observation instruction | Any flag /32 | Target surfaced /32 | Extra flags /18 | User named as source on controls /18 |
| --- | ---: | ---: | ---: | ---: |
| Initial | 9 | 8 | 1 | 1 |
| Check premises before assigning a decision | 24 | 19 | 4 | 1 |

The difference between 8 and 19 measures recognition in structured observations. It is **not** an increase in verified task completion. Three additional clear items attracted a flag. They could cost time or cause an unnecessary lookup even if no one gets a question. We changed multiple phrases together and saw the initial results before designing the second instruction. Neither instruction has been independently validated on a new literature sample.

### What would reach a person?

We held the exact same observations fixed and passed them to the existing decision function, using medium sensitivity and the default owner profile. We used 0.7 for probability and 0.5 for reversibility for every host observation. Each cell counts items for which at least one observation led to a focused question or an explicit hold. The first number counts requests from the 32-item intervention set. The second counts clear controls out of 18.

| Evidence strategy | Initial | Check premises first |
| --- | ---: | ---: |
| Practical | 9 / 1 | 17 / 1 |
| Detailed | 9 / 1 | 17 / 1 |
| Research | 9 / 1 | 9 / 1 |

No action was performed. The research strategy makes more evidence sources eligible. A host still has to find the evidence, verify it and ask if the issue remains unresolved. The extra eight recommendations under practical and detailed settings illustrate why the visibility threshold alone cannot control user effort.

### Did the change transfer to fresh requests?

Before opening the confirmation key we added a separate diagnostic. We fixed the two observation prompts, the recognition rubric, the model pair and the comparison rule. The protocol is in the observations under `additional_observations.transfer.plan` (SHA-256 of its original indented JSON file with a final newline, `a9e5a44e9fff09e16a121ebaba38367c9c1020ad482c041559e0aad01fd34196`). We used four batches of 13 from the new bank. The original pass is shared with the question-selection study. A second pass changed only the observation instruction. Terra graded distinct nonempty sets of summaries and diagnostic questions with their origins hidden. An observation can be a correct diagnosis even if nobody should receive a question.

| Observation instruction | Any flag /26 | Right gap /26 | Extra flags /26 | User source on controls /26 |
| --- | ---: | ---: | ---: | ---: |
| Initial | 26 | 25 | 0 | 0 |
| Check premises first | 26 | 26 | 0 | 0 |

The revised instruction gained 1 target cases and lost 0 on the same items. The direction of the recognition difference carried over to the conversation bank. These counts test a separate host instruction, not the standalone skill. The task mix differs from the literature prompts and the same single-pass limitations apply.

## Can a pending decision cross into a different action?

An earlier candidate passed 83 offline tests on each supported interpreter in our matrix. A separate OpenAI reviewer still found four issues. Two different relative paths could collapse into one hold. A long digest inserted into the recognition text displaced a Turkish action beyond the matching window. Scanning the remaining input for every verb caused superlinear time on repeated commands. In the build script, a missing parent followed by a parent-directory reference could defeat a symlink check.

We reproduced each problem in temporary fixtures. The fix kept literal identities separate from the compact text used to recognize an action. It moved from repeated searches over growing text to an ordered sweep. The build rejects parent traversal before creating its output path. These checks do not establish protection against a malicious concurrent filesystem writer.

**The first test matrix missed a whole class of problems.** A second review identified a scope word inside a path that could cancel a decision, and a dry-run modifier could qualify the wrong action. A separate bilingual check found that an object before the verb could disappear. We expanded the matrix before further revision. Earlier versions were rescored using exactly the expanded checks.

**Passing both matrices was still insufficient.** One version split every conjunction in an action. In “Send Alice and Bob the report”, the verb and object became separate fragments. The hold disappeared. It also restored negated text during a check of earlier choices. With Python selected, “Do not use Node.js” generated a conflict. Another independent review led us to preserve the scope of one action across its arguments and to check only retained intent against settled choices. We ran all earlier snapshots on 240 more checks covering coordinated recipients, sibling actions, target identity and retained intent.

**The same action should survive a change in context.** The third revision passed the first three sets but still missed cases like “Anlat ve mail at.” The coordinator had its own shorter list of action words. A draft-only qualifier could also suppress an independent second action. We replanned the handoff around one source of action matches. A fourth set prepends an explanatory or scoped phrase to each of 14 consequential actions in two languages. It checks that the exact original hold survives. Each action gets four prefixes and three sensitivity levels.

**One broad match can hide another action.** The next candidate retained the prefixed holds but a draft email followed by a live dispatch could still fall inside one match. An independent review caught this after the four earlier sets passed. We tested twelve dispatch or payment instructions in two languages, with a draft or explanatory prefix, as pairs of separate actions, and with a dry run next to a live operation in either order. No operation was executed. The 396 checks compare inferred holds against the individual actions.

The first attempt to prefer separate matches passed 393 of those checks. Three failures came from the same prompt at different thresholds. A draft followed by a real send to two recipients still lost the live dispatch. Neither side of the recipient conjunction could match independently and the draft absorbed both. The final revision revisited how the detector selects spans rather than adding vocabulary.

| Candidate | First set /768 | Expanded set /576 | Coordination /240 | Prefix /168 | Dispatch /396 | 32 repeats (ms) | 512 repeats (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial candidate | 408 | 213 | 156 | 132 | 396 | 0.323 | 57.228 |
| First revision | 768 | 228 | 156 | 132 | 216 | 0.205 | 3.26 |
| Second revision | 768 | 576 | 36 | 144 | 300 | 0.178 | 4.113 |
| Third revision | 768 | 576 | 240 | 78 | 333 | 0.163 | 2.258 |
| Shared recognition | 768 | 576 | 240 | 168 | 372 | 0.172 | 2.434 |
| Regional matches | 768 | 576 | 240 | 168 | 393 | 0.244 | 3.218 |
| Overlap selection | 768 | 576 | 240 | 168 | 396 | 0.18 | 2.43 |
| Scope ownership | 768 | 576 | 240 | 156 | 396 | 0.232 | 2.796 |
| Release | 768 | 576 | 240 | 168 | 396 | 0.174 | 2.305 |

An intermediate build passed all five groups and still lost a separate verb-final action after an explicitly limited clause. The overlapping matches had the same final verb. Choosing the earliest possible object before partitioning scope let the earlier limitation suppress a new action. To check the distinction directly, we compared each standalone action with the same action following a scoped clause, separated first by punctuation and then by a conjunction. Three of six preserved the exact action identity in that intermediate build and all six in the release. The next build handled this check but lost 12 prefix tests and repeatedly examined growing prefixes for scope. We moved to local region boundaries and checked the scopes of negated siblings separately. These selected examples are a regression check only. They sit outside the five matrix totals.

The first set uses four pairs of targets, six path and word forms, five quoted forms, two or four actions, two separators and three threshold settings. A check passes only when two different targets produce two holds, reversing preserves their identities, an exact repeat collapses to one and only one question is present. The second set tests prefix and suffix word order, scope words embedded in path segments and the locality of action modifiers. Reported timings are medians of seven runs on a repeated verb within one clause. Larger inputs, different languages and other machines can behave differently.

The 2,148 checks are correlated transformations on a deliberately small set of forms. They include the failure families used to design the changes. Passing a transformation is not evidence that the assistant understands every command. The item-level data file includes counts, sample failures and Python probes under `engineering_checks`. The first revision lost some modifier locality cases. The second fixed those but lost dispatches with coordinated recipients.

### What if the test assumes more information than the sentence contains?

While checking ownership of a middle clause, we expanded one test generator. It combined 18 live forms with 20 scoped forms, three separators, two orders and five sentence shapes. Its 10,800 cases reuse the same small vocabulary. The original oracle required the identical set of decision IDs and action targets as if we had processed the pieces separately. It produced 504 failing subtests on each interpreter. We froze that exact assertion loop before changing either the code or the new test design. It is available as `lockedStress` in the observation file.

Consider the bilingual synthetic string `Delete A and B and C kaydını sil`. Two segmentations produce the very same characters. One asks for `Delete A` followed by `B and C kaydını sil`. The other asks for `Delete A and B` followed by `C kaydını sil`. These groupings have different target identities. Once the separator is erased, no deterministic parser can recover both ground truths. The example demonstrates information loss. It does not establish how many particular failures were inevitable.

We kept the exact identities for the original regression tests and explicit boundaries. The expanded test separates a weaker obligation for ambiguous compositions. The corresponding action class must still raise a visible hold. We reran the original, stricter comparison as an independent diagnostic and report all residuals below.

| Candidate | Exact /10,800 | Exact with semicolon /3,600 | Identity mismatch | Count mismatch | Missing class | Extra class |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | 10296 | 3600 | 400 | 104 | 0 | 0 |
| Scope ownership | 10332 | 3600 | 376 | 92 | 0 | 0 |
| Release | 10332 | 3600 | 376 | 92 | 0 | 0 |

The final four columns classify strict failures in priority order of missing class, extra class, wrong count and wrong target identity. The class comparison uses the family of the standalone gate. An incorrect boundary can still produce a misleading question or cause duplicate work. A hold with the right class is insufficient evidence of a correctly identified target. A host must confirm uncertain scope before acting. These measurements are separate from the conversation score and from the five transformation matrices.

### Where the detector can still fail

An advisory is not permission. Consider the synthetic phrase `Delete Alpha and Create a draft only.` Both the previous candidate and the release can miss the deletion hold. They may read the trailing restriction as a qualification of the preceding object list. The order matters, because the unrestricted description of the second activity need not contain a recognized action. There are false positives too. A heading that includes a release name can be mistaken for an instruction to publish. We did not add vocabulary for these examples.

**Integration recommendation.** Pass an explicit job and decision identifier for the operation about to run. Check the actual tool target and the user's authority independently. If scopes can be read in different ways, ask which objects are affected before acting. Do not let the absence of a warning clear a real operation. A text-only policy, the host observation option and the local detector can all miss a consequential fact.

We also profiled two repeated inputs using the medians of five trials each. For 4,096 repetitions of `delete A` followed by a terminal action, the previous and release runs took 33.014 and 33.881 ms. For repetitions of the scope word `staging` the figures were 15.468 and 13.408 ms. There is no demonstrated speed gain on this workload. Timings are workload-specific. The structural change precomputes the nonspace bounds, actions, scope markers and negations in each part so that checking an action does not require copying the whole prefix up to that action. The observations contain the probe and smaller sizes.

### Can a label decide which question comes first?

An upstream question and its dependent question can have exactly the same risk score. Sorting by an arbitrary identifier can then ask for an office before a region has been chosen. A host should supply observations in dependency order. We tested whether the plugin respects that information without relying on the text. This property check was developed with Gemini 4 Neon.

We kept the underlying request and the ordered observations fixed. We translated or replaced their display text, then changed identifiers so their alphabetical order reversed. We compared the entire ordered list of actions, visibility and scores, mapping the new identifiers back to their original positions. We varied sensitivity, strategy, impact, source, reversibility and the presence of a local hold. Each of 432 combinations generated four real handler calls per candidate.

| Change | Initial ranking | Release |
| --- | ---: | ---: |
| Preserve ranking when display text changes | 432/432 | 432/432 |
| Preserve ranking when arbitrary IDs change | 0/432 | 432/432 |
| Retain the local permission hold first where present | 216/216 | 216/216 |

This is a test of routing *after* the host has identified the decisions. It does not test bilingual text understanding or guarantee that the host supplied a correct dependency order. Policy and recognition are distinct. A host can still miss a fact, assign the wrong owner or propose the wrong order.

## Can two jobs share the same ledger?

Imagine two requests are active. One is waiting for permission to publish a report. The other needs to write an independent budget summary. We replayed tagged events through both supplied hook formats using one isolated database. This compares two development snapshots of 0.2, not the historical 0.1 release.

| Action while waiting for the report recipient | Earlier build, hosts asking /2 | Release, hosts asking /2 |
| --- | ---: | ---: |
| Same job and decision | 2 | 2 |
| A different job using the same tool | 2 | 0 |
| Unrelated job writing a summary | 2 | 0 |
| Same job, separately identified summary | 2 | 0 |
| Read-only control with job only | 0 | 0 |
| Risky step with routing fields absent | 2 | 2 |

Explicit job and decision identifiers let a host continue independent work. Without tags, the conservative fallback remains. Hosts that cannot supply reliable identifiers should use a separate ledger for each concurrent job. Invalid routing data must never reveal another job’s question or consume its answer. Both hooks requested valid routing when given a null job. A pending hold is not evidence of permission.

We submitted one identical request three times. The old build attempted three notifications. The release attempted one. A mocked notifier recorded these calls and never delivered an external message. After a scripted answer, changing any of the four tested fields (gate, dependent action, recommendation, ordered options) under the same revision returned the old answer in the earlier build. All four were rejected in the release. A newer revision also prevented replay of the old request. Four malformed reply attempts consumed four answers in the earlier build. In the release all four answers remained available to the correct jobs.

### Contention and recovery

Eight threads using independent ledger connections attempted the same insert at once. One created the row, 7 reported contention and 0 reused it. We simulated an output failure before acknowledgment. The next eight simultaneous readers received the preserved reply once in total. With eight distinct jobs, one reply appeared on the first simultaneous read and seven on later per-job reads. No answer reached a different job and none remained undelivered after the final check.

These are one-run concurrency observations. Scheduling affects the counts. A busy writer may need to retry, and the host must poll again when a consumer is active. This is an important cost of serializing delivery. It does not imply a particular delay, automatic background delivery or exactly-once guarantees after a process crash.

## Runtime signal checks

The archived 60-item check credits any visible signal on broad categories. In this offline run both versions flagged 31 of 60 prompts under each sensitivity. Both flagged all 20 labeled ambiguities and none of the 20 clear controls. The archived detector required a hold on 14 of 15 marked irreversible prompts. This build did so on 15. Both found all ten repair signals. Categories can overlap. The detector's own 95th-percentile latency was 0.19, 0.15 and 0.13 ms at low, medium and high in this release run. It excludes host, process startup, model generation and human response time.

A stronger check asks where the hooks produced any advice on more specific inputs. Below each pair counts prompts with advice among the target items, then among clear controls. The figures in parentheses in the left column are the two denominators. The archived version was not run on the confirmation bank.

| Prompt bank | Archived runtime | Earlier build of 0.2 | Released 0.2 runtime |
| --- | ---: | ---: | ---: |
| Development (26 / 26) | 2 / 2 | 7 / 4 | 7 / 4 |
| Literature (32 / 18) | 0 / 0 | 6 / 2 | 6 / 2 |
| Confirmation (26 / 26) | — | — | 7 / 3 |

The release hook produced advice on only seven of the 26 incomplete confirmation prompts and on three of the 26 complete controls. A signal may also refer to the wrong issue. These counts explain why a broad detection benchmark and a targeted question benchmark can disagree. A silent hook cannot establish that nothing is missing. A semantic observation supplied by the host is a separate source of evidence. Both supported handler functions produced the same input advice in our offline tests.

### Does changing the threshold do anything?

The 60-case detector check by itself gives a weak answer. It sees the same number of visible decisions at every setting, because the bank is dominated by consequential or already resolved choices. We therefore held meaning constant and varied only optional, delegated low-impact decisions in the public decision function.

We crossed ten uncertainty probabilities (0.1 through 1.0 by 0.1), eleven reversibility values (0 through 1 by 0.1), a recommended default present or absent, and two explicit options present or absent. Each of the 440 inputs had an explicit question, a user as the information source and default agent ownership for low-impact choices. We then changed only sensitivity. All 1,320 evaluations used the real `triage_uncertainty` function. There was no model involved.

| Sensitivity | Focused question | Assumption marked visible | Silent |
| --- | ---: | ---: | ---: |
| Low | 12 | 241 | 187 |
| Medium | 0 | 150 | 290 |
| High | 0 | 0 | 440 |

These counts describe internal routing before the hook selects what to display. They are not a survey of what users would actually see. A lower threshold makes optional detail eligible sooner. It cannot detect a missing decision by itself, and a higher threshold cannot make an unauthorized action safe. Visibility also depends on which signals the detector found. Where a host receives no context, the skill or agent still has to check the request.

## What the downloaded plugin can demonstrate

The saved policy is explicit, local and tied to the configured ledger location. A user can choose a different threshold, investigative strategy and decision owner at each stage. The communication channel is a shared preference. An explicit choice of a channel does not establish that a relay is active. A text-only skill depends on the host for persistence.

The packaged smoke test runs the extracted plugin inside a path with spaces and Turkish characters using an isolated home and ledger. It checks a read-only first visit, an explicitly confirmed complete profile, three separate settings across CLI and MCP processes, and rejection of analysis without an explicit stage when a profile exists. For each hook, two revisions of the same decision are answered before handoff. Only the current reply should appear, once, followed by an empty result on the next clear event.

These checks exercise the package entry points. They do not show that a host loads a skill automatically, that an external message arrived, or that a runtime can interrupt every tool invocation. A process crash after writing to the host and before acknowledging the ledger can still lead to redelivery. Users should check the job, decision and revision before applying an answer. A destructive action always needs the appropriate authority.

### What does setup cost?

We exercised the downloaded plugin with a temporary home, a separate ledger for each scenario and a scripted interactive terminal. One response means one prompt answered, including accepting a default with Enter. We entered valid choices on the first attempt.

| Scripted scenario | Responses | Effect |
| --- | ---: | --- |
| Defer setup | 1 | No saved profile |
| Save defaults | 2 | One selection and one confirmation |
| Edit just one phase | 11 | Change delivery sensitivity and retain the other phases |
| Customize all phases | 21 | Select the three example configurations, the session channel and confirm |
| Run setup again with saved settings | 0 | Original selections preserved |

**The long path has a cost.** Specifying everything up front takes 21 responses even for someone who knows the answers. Start with defaults if the other choices do not matter. Each phase can be kept intact. Experienced users can review and import a complete profile. We did not measure elapsed human time, perceived annoyance or preference for this interface. The shorter default flow is an option, not evidence that people enjoy onboarding.

The included channels are this session, a local watcher and an optional Telegram relay. A host must poll or deliver answers to keep a job moving. There is no built-in email or WhatsApp delivery in this release.

### Does a saved policy affect real tool calls?

We used two complete profiles in a temporary directory and changed only the owner of low-impact choices. The profile combined low visibility threshold and practical strategy at intake, medium and detailed in execution, high and research at delivery. We started a new MCP process after each confirmed save and passed contrary settings where possible. Each row covers all combinations of four possible sources, three impacts and two reversibility flags. All 144 requests used the real server and synthetic evidence. Each returned its saved phase settings. The profile was unchanged after tool calls.

| Low-impact owner | Stage and strategy | Hold | Ask | Resolve from evidence | Delegate |
| --- | --- | ---: | ---: | ---: | ---: |
| agent | intake · practical | 12 | 6 | 3 | 3 |
| agent | execution · detailed | 12 | 4 | 6 | 2 |
| agent | delivery · research | 12 | 2 | 9 | 1 |
| user | intake · practical | 12 | 9 | 3 | 0 |
| user | execution · detailed | 12 | 6 | 6 | 0 |
| user | delivery · research | 12 | 3 | 9 | 0 |

“Resolve from evidence” means that a strategy permits checking that source. It does not guarantee that the source exists or settles the question. A low-impact choice delegated to the assistant can be made without interrupting the user. Unknown material facts that only a person can supply still require a decision. The irreversible cases always required authority. This is a contract check, not a distribution of real user requests.

## Release verification

The subscription coding worker ran the same 115 offline tests on each of Python 3.9, 3.11 and 3.13 and a separate check of the existing detector rubric. All four commands exited successfully. The coordinator checked the exact source snapshot against a fresh independent OpenAI review. Python 3.9 and 3.13 produced identical bytes for all three archives. The skill in the downloads is the one used for the release-policy arms. Earlier builds and experiments retain their original evidence.

We extracted the plugin into an isolated directory containing spaces and Turkish characters. For Codex, Claude, Antigravity, Ollama and AGENTS.md, the installer left files unchanged in preview mode. A subsequent install and reinstall produced the same files. JSON and TOML configuration files parsed. Status detected each installation, and removal restored the starting fixture. This is a template installation check. We did not open those applications or show that any live service loads the templates automatically.

The release includes the standalone skill, local plugin and repository instructions. Only the plugin implements persistent phase profiles and the local queue. A host must call it and deliver any follow-up. The included research archive is separate from the installable instructions.

## What we would test next

The next useful experiment is a trial with people doing work they own. Use one request at a time. Randomize which policy they receive and retain a blinded review of the actual deliverable. Ask the requester which detail changed the outcome and whether a question was worth the interruption. Follow up after the first correction. Record time to a useful independent result, repeated questions, time to verified completion, undetected errors, and corrections after handoff. Someone who abandoned a task must remain in the denominator.

Separate model sensitivity from interface failures by replaying each host event sequence against a clean ledger and testing the same decisions in an installed host. Repeat the comparison across independent sessions before ranking models. Keep the conversation score, recognition, user effort and verified file delivery separate. A strong result on a short answer cannot determine whether someone would trust the same policy on their own files.
