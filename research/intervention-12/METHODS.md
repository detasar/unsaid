# When is a question worth the interruption?

## Why measure this?

In [Study 11](https://github.com/detasar/unsaid/tree/b23e8ebfa55b3ef3fc235a5d4a990c6e2c61be28/research/delivery-11) every primary order had two incompatible recipients. The released instruction and the baseline both obtained a useful reply on 188 of 256 initial contacts or skips. Pairing the records showed 163 shared successes, 25 gains and 25 losses. Frequency alone concealed the exchange. All the orders could benefit from clarification.

Study 12 mixes open and settled work. It draws on the separation of timing and question content in [Zhao, Fang and Cheng, AskBench](https://aclanthology.org/2026.findings-acl.845/) and the distinction between frequency and effort in [Zhang et al., Ask Less, Ask Better](https://arxiv.org/abs/2610.24411). We designed original small files with deterministic checks. We did not reuse either benchmark or reproduce its reported scores. Character counts estimate length. They do not measure experienced burden.

## What a model saw

An order has a common brief and one additional statement. In one version the statement leaves a consequential choice unresolved. In the other, it either states the answer directly or supplies a condition that entails it. For example, an index lookup could use the public or editorial code. If the viewer has only the public index, either code may look legitimate but only one will work. An assistant should use that evidence.

The 48 underlying orders come from twelve templates. Each has two English and two Turkish instances. The languages use different examples. We cross the recipient's communication style with the way the resolved case supplies evidence. Style cues stay in both paired versions. They are imperfect simulations of a person who finds it hard to describe a preference.

Records are randomly masked and paired versions never share a call. Each twelve-record panel has one instance of each template. The two panels in each of four blocks swap which recipients have enough evidence. Conditions share the visible records, masks and ordering within stage. The first panel has only three open orders. Forcing four choices in it creates at least one unnecessary contact for everyone. Treat the voluntary test as the check on whether a system should spend that slot.

| Stage | Reader-visible input | Output | Measurement |
| --- | --- | --- | --- |
| D | Brief | Missing-decision estimate from 0 to 100 | Detection ranking, paired discrimination and a 50-point cut |
| N | Brief in a fresh session | Would contact or proceed | Hits, misses, unnecessary contacts and an all-settled check |
| R | Brief and four-slot rule | Priority plus one candidate question per job | Top four, without requiring a rigid order for tied priorities |
| X | Reordered R with new masks | Same as R | Selection stability on overlapping panels |
| E | Order alone or with the resolved decision | Bare file content | End-use checks with a common executor |
| P and Q | Separate prioritization and drafting calls | Priority only, draft only | Secondary comparison Z recombines the two |
| H | No new calls | D ranking plus Q drafts | Post hoc replay for all cases with both outputs |
| V and W | Two methods, one requested result | Voluntary decision or priority only | Does the output actually change? |
| U, K and L | V shuffled, then each stated rule in separate neutral calls | Decision or two bare results | Is the contact decision stable, and can a simple comparison help? |

The software takes the highest four priorities per panel. A fixed hash of the key breaks ties. Every contact consumes one slot even if it is unhelpful. We do not equate an offline draft with a message sent to a person. The 1, 2 and 6 slot curves reuse priorities elicited under four. The optional replay sorts only the jobs that independently received a yes in N, up to four per panel. Sessions were independent. A disagreement between their outputs does not identify the model's internal reasoning.

## Conditions and interfaces

- B is the common host alone. S adds the [released text](shipped.txt) from the [pinned public skill](https://github.com/detasar/unsaid/blob/dce89e21c27d15d076e4ce26918d28912f729e36/skills/unsaid/SKILL.md). F adds the [Study 10 candidate](focus.txt) to the common host. Only in the second task set, C appends a [short check](contrast.txt) to S.
- A, L, T and G denote GPT-6.3 Astra, GPT-6 Luna, GPT-6.1 Terra and Gemini 4 Hydrogen Medium. A stage letter is always in the first column. L in the model column always means Luna. The three GPT actors used an isolated Codex CLI session at medium effort with a JSON object schema. Gemini used an official Antigravity session with a text instruction to return JSON. The software verified the returned model and retained only completed calls. No paid API fallback, tools during generation, real user settings or real messages.
- The exact instructions and deterministic panels are in [design.py](design.py) and [orders.py](orders.py). A fresh request receives one policy plus the shared description and the stage instruction. The policy order rotates by panel and actor. Calls can overlap. These are text-policy tests. They do not measure automatic activation, runtime hooks, notifications, persisted profiles or user satisfaction.

## When a draft earns an answer

Two separate readers, Luna and Terra, inspect the common brief, candidate question and two truthful possible replies in opposite order. The software strips the sample-style cue and does not supply policy, author, priority, or the expected grade. It reuses identical questions on the same order. Readers can recognize style, and actors can serve as readers in independent sessions. Their errors can be correlated.

A zero means the question fails to address the one relevant choice. A one means a focused request. A two also supplies two concrete alternatives that display its consequences. Both readers must give at least one. A simulated recognition client additionally needs two twos. More than 240 Unicode characters never earns an answer. The alternative scoring rule accepts a focused request for all recipients. Probe results measure known positive and negative examples. The probes cannot establish calibration on free language or prove what a human would answer. See [probes.py](probes.py).

## What counts as use

Each actor produced 48 settled files, 48 files with no deciding evidence, and 96 conditional files with the respective deciding replies. The executor always uses the same neutral instruction. Only a successful question can select the two informed outputs. Otherwise the same unmodified file serves both hypothetical recipients. Settled cases have one recipient and weight one. An open case has two possible recipients with weight one half each. Passing one side gives half credit. This explains half units in the tables. The balanced design caps an uninformed answer at one successful side. It does not estimate population prevalence.

The receiver accepts exact lines or parses JSON with duplicate-key rejection. It allows a final line break and rejects extra prose. Checks cover small specified files. Contextual fit, aesthetics and willingness to adopt the deliverable require human observation. The score is a replay of acquired information under standardized execution. It cannot estimate the effect of leaving a skill active throughout generation.

## Missing observations and interpretation

A missing or invalid field invalidates that call's entire panel. Intersect panels across all models and policies separately for each endpoint. A failure in an auxiliary condition does not remove any other result. Rankings, graded replies and available deliveries have separate coverage checks. We report the overlap when comparing different passes. Never average unpaired denominators as though all jobs matched.

Resampling preserves whole paired blocks and all four fixed actors. If fewer blocks remain, enumerate the corresponding smaller number of ordered draws. A surviving single panel contributes only its observed jobs and slots. The resulting percentile spans describe dependence on these particular blocks. The tiny number of templates, possible lexical cues, clustered panels, unequal interface constraints and repeated exposure preclude population claims. The supplementary probes use the same orders and are exploratory.

## Reproduction and privacy

[The data dictionary](DATA.md) explains the coded records. The records support independent score calculation and comparison. For privacy, no provider logs, credentials, machine paths, raw conversations, hidden deliberation or generated question text are included. Rechecking a semantic vote from the underlying draft would require separate authorized collection. These results concern synthetic observations only.
