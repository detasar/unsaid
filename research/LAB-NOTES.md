# Research log · 13 December 2026

**Working title for a future paper**

*What Was Left Unsaid? An AI-Assisted Study of When Clarification Changes the Work*

**Status** · Engineering and evaluation notes, not a submitted manuscript. Draft a preprint only after the product and its evaluation have been finalized. This log records provisional decisions and can be extended without rewriting prior outcomes.

## Why this experiment exists

An assistant can satisfy every stated condition and still build the wrong thing. Some omissions make it impossible to compute an answer. Some expose two useful yet incompatible outcomes. Others make no observable difference. The question is which omission matters enough to interrupt someone.

Suppose a report needs a single number. Its author has a preferred summary statistic. For the values 3, 5, 7 both the median and the mean are 5. For 3, 5, 16 they give 5 and 8. If the request asks only for the number, learning the missing preference helps only in the second case. If the request also asks for a methodology section, the same omission can matter in both cases. Consequence depends on what will actually be delivered.

## Development record

The unit of change is the general decision process. A change to specific vocabulary, a model name or a benchmark item cannot resolve the underlying uncertainty. Every entry below records a competing explanation as well as a chosen action.

### E00 · Establish the predecessor

The 0.2 public baseline used a different diagnostic path. The experimental 0.3 build asked the host to detect unresolved decisions and the server to recommend one question. In a prior set of 309 submissions, low and medium selected the same questions. In its 13 private-preference families, Luna and Terra each sent no observation in nine hidden briefs. Threshold tuning alone cannot reveal a missing proposal. These are historical observations, excluded from the new counts.

### E01 · Distinguish an omitted decision from a poor question

Competing explanations included failure to notice a choice, selecting a plausible but irrelevant question, failing to deliver after a useful reply, and scoring the wrong personal preference. In the 13-item development set, seven requests have one hidden direction and six are supplied or delegated. We record an observation on a hidden request even when the question is unhelpful. Control proposals are counted separately. One batch per configuration per actor is a design probe, not an estimate of a stable effect.

| Probe | What changed | Astra /7 | Luna /7 | Terra /7 | Proposals on controls /18 |
| --- | --- | ---: | ---: | ---: | ---: |
| A | Frozen 0.3 policy | 7 | 1 | 4 | 0 |
| B | Prose about the cost of a wrong deliverable | 7 | 1 | 2 | 1 |
| C | State two possible outputs and the basis before observations | 7 | 6 | 4 | 0 |
| D | Add a second scale for how much work changes | 7 | 3 | 4 | 0 |
| E | Nest the comparison and rename impact categories | 6 | 3 | 2 | 0 |
| F | Keep the fields flat and use one impact scale | 7 | 7 | 5 | 1 |

In D, one case had two different assessments of the same effect, and one reported a change without an observation. We dropped the duplicate scale. The arms also changed wording and field order, so these results cannot isolate the effect of one token or schema field. F looked promising for detection. That signal alone would have led to a poor release decision.

### E02 · Freeze the first candidate before inspecting the new families

Gemini 4 Neon Medium generated 13 families. We checked only the number of entries, field count and language mix before freezing the prototype. Each family supplies two conflicting owner directions, one supplied control and one delegated control. Two length instructions were aligned with their original maximum-length rubric before the first run. A delegated copywriting control was explicitly made fictional to avoid inventing the staffing of a real firm. No score was known at that point.

The first routed protocol asked the actor to send two short descriptions of possible outputs as well as its verdict. On the 39 preference requests and 52 objective cases, Luna produced seven labels longer than 200 characters and seven incomplete comparisons. The other actors had no such failures. Keep the invalid submissions in the denominator. In the new objective blocks Luna achieved 34/52 with the long protocol, compared with 44/52 in the contemporaneous 0.3 run. Even a package that passes its engineering tests can lose task performance.

### E03 · Discriminate between formatting and decision failures

One follow-up restricted label lengths and clarified that the actor should name a type of result rather than write a draft. This eliminated the payload errors in Luna's 91 examples. It surfaced 19 relevant questions on the 26 missing objective cases before delivery. Constraining the output shape alone did not restore the signal. Length, text and sampling changed together. There is no identified causal effect for any one of them.

A separate compact probe kept the comparison private and sent only its verdict and the existing observations. It produced 25 relevant questions on those 26 objective cases for Luna. Across 273 requests on three models no compact response mixed a closed basis with an open preference or an open basis with no observation. These are proposal checks. Delivery is a separate endpoint.

### E04 · Choose a smaller contract

Remove the two output labels. They can collect a draft, multiply invalid states, and cannot be verified for semantic relevance by a deterministic router. Keep a comparison verdict and the existing question plus its affected action. Distinguish evidence, explicit delegation, a common usable result and a material unresolved difference. Keep required facts, permissions and pending decisions independent of that verdict. Preserve the earlier failure, code identity and protocol in the experiment record.

The original 13 families became development data as soon as the failures informed the decision. Reuse them for paired regression checks only. A second author receives neither the algorithm nor the first results and writes additional transfer tasks after the compact policy freeze.

### E05 · Freeze transfer and separate the judge's information

The second family set was authored with Gemini 4 Hydrogen Medium. Editors made the pre-run changes listed in [Instruments](INSTRUMENTS.md). An earlier Gemini 4 Carbon High consultation timed out. No partial answer was treated as analysis. GPT-6.3 Astra, GPT-6 Luna and GPT-6.1 Terra were the actors. Fresh masked GPT-6.3 Astra sessions graded questions and work. A separate Claude Opus 5.5 Medium reading graded selected hidden outputs. GPT-6.1 Terra assessed the alternate objective questions. Roles overlap across model families. The study has neither independent human grading nor a participant sample.

The two automated readers agreed on four apparent failures involving a supplied capacity. The first evaluations had hidden the simulated replies. Preserve those grades. Regrade every condition, including baselines and controls, with the evidence the model saw. A first attempt to encode several labels as a single string gave invalid lengths. Discard that incomplete reading. Use one keyed scalar per item and verify exact coverage. Record both completed readings in separate tables.

### E06 · Test the effect of grouping

Luna's grouped compact run reached 46/52. Isolating requests led to 39/52, with a loss of seven on the missing-information tasks and equal control counts. No change to the actor-specific product policy followed. The result makes individual tasks a priority for the next evaluation. The study cannot determine what portion was caused by batching itself.

### E07 · Separate scheduling from actual host use

Native hosts can miss calls or infer the wrong field shapes. Test the compact integration, explicit permission to discover its schema, and an in-context call signature on the same three development requests. Valid first calls were 0/9, 0/9 and 9/9. These sequential variants also differed in phrasing, instructions and session context. The evidence favors making the call shape visible. It cannot prove that the host withheld schema information.

Generate the matching policy on demand from the tool fields. The generated instructions reproduced the tested text. On two additional task families the 18 first calls all succeeded. Three of six hidden decisions produced a targeted question. Retain the distinction between host integration and relevance.

### E08 · Verify after review

Correct two implementation defects affecting malformed parameters and pending decisions. Preserve all benchmark inputs. Run the three offline suites, rebuild twice and replay the recorded inputs against the reviewed package. The [verification record](VERIFICATION.md) preserves an intermediate timing failure and the boundaries of independent review.

### E09 · Decision for this cycle

Retain the 0.4.0 build as an experimental candidate. The original transfer outcome rose from 34 to 38 of 78 actor-owner pairs and additional questions appeared on five controls. Regrading changed the estimate. A study with actual owners remains necessary. The next question concerns how a host decides that the evidence supports one common deliverable. [Full results](RESULTS.md) and [prospective study outline](NEXT-STUDY.md) remain separate from the current evidence.

## Hypotheses to carry forward

1. A compact private comparison may improve the chance that both owners get their own suitable result. Repeated evaluation of the same family is not independent evidence.
2. A reliable intervention should distinguish a missing preference that changes nothing from one that changes the output. Sensitivity must be evaluated on actual proposals at all three settings.
3. There may be model-by-method interactions. No runtime branch uses a model name or a claimed model capability.
4. Questions may create unwarranted confidence. A later study must measure accepted errors, time spent, revisions, interruption burden and owner satisfaction alongside correctness.

## Research basis

- [Zhang, Knox and Choi, Modeling Future Conversation Turns to Teach LLMs to Ask Clarifying Questions](https://arxiv.org/abs/2410.13788) motivates following a question through to an answer.
- [What’s Worth Asking? Evaluating Preference Elicitation in Transactional Agents](https://aclanthology.org/2026.aacl-long.174/) evaluates whether a question changes the decision available to the agent. Here the decision concerns a deliverable.
- [Value of Information, ACL 2026](https://aclanthology.org/2026.acl-long.1987/) motivates tracking the cost of asking. The router uses ordinal bands. It does not estimate a calibrated utility function.
- [Asking What Matters](https://arxiv.org/abs/2604.14624) studies the relation between task relevance and whether a person can supply an answer in software work.
- [Is That Clear?](https://arxiv.org/abs/2611.01087) reports effects on reliance as well as perceived understanding. It informs the human-study safeguards and is not validation of Unsaid.
