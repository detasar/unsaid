# Study 10 · Experimental record

## Design rationale

A user can leave a crucial expectation implicit even when the model knows how to complete the task. An assistant has at least three opportunities to fail. It can miss the relevant decision, interrupt at the wrong time, or apply a useful reply incorrectly. This study isolates the first two and measures an independent downstream proxy. It does not claim to have measured the entire path with one population.

The two earlier prototypes and the first Unsaid experiments are mapped in the [historical record](https://github.com/detasar/unsaid/blob/3dabf4d2443c9828f413e2b514caecfbd1acf696/research/HISTORY.md). Those scores belong to their own instruments. The earlier 47/52 delivery threshold is not transferable to a new paired measurement.

| Prior observation | Implication for the present study |
|---|---|
| [Study 05](https://github.com/detasar/unsaid/blob/3dabf4d2443c9828f413e2b514caecfbd1acf696/research/v0.5.0/ROOT-CAUSE.md) examined 28 silent decisions. The router had been given nothing to prioritize. | Study recognition separately from user-facing communication. |
| [Study 06](https://github.com/detasar/unsaid/blob/3dabf4d2443c9828f413e2b514caecfbd1acf696/research/acceptance-06/README.md) observed 18/72 outcomes with no cue and 50/72 with a supplied direction or example. | Withhold the candidate fields from actors. |
| [Study 07](https://github.com/detasar/unsaid/blob/3dabf4d2443c9828f413e2b514caecfbd1acf696/research/discovery-07/RESULTS.md) showed how useful relevant prior work could be in a small pilot. | Respect known constraints. Evaluate the harder case without history. |
| [Study 08](https://github.com/detasar/unsaid/blob/3dabf4d2443c9828f413e2b514caecfbd1acf696/research/questions-08/RESULTS.md) found that the first rewrite asked more yet achieved 100 rather than 106 accepted choices out of 192. | Count communication and precision separately. An open fallback can be useful. |
| [Study 09](https://github.com/detasar/unsaid/blob/3dabf4d2443c9828f413e2b514caecfbd1acf696/research/examples-09/WRITING.md) raised definite votes from 63 to 77 without changing transfer, 81/128 in both conditions. | Hide previews and test whether the assistant recognizes a consequential difference first. |

## What informed task selection

The [August 2026 ChatGPT usage report](https://openai.com/index/how-the-world-is-putting-chatgpt-to-work/) discusses editing, coding, analysis and growing multimedia use. [OpenAI Signals](https://openai.com/signals/research/2026q1-update/) describes the importance of written and visual work and notes that its consumer-plan analysis excludes Codex. [GDPval](https://openai.com/index/gdpval/) illustrates the range of professional artifacts and their dependence on context.

These sources informed **coverage**, with equal case counts across areas to keep small categories visible. We did not copy popular posts, identify users, mine conversations or present our synthetic mix as a traffic-weighted sample. The 64 original tasks cover slides, writing, coding, data, visual design, research, learning, operations, product, planning, audio and video, automation, translation, service, engineering and everyday activities. Two English and two Turkish jobs per area are distinct. Differences across these subsets cannot establish a language effect.

## Related evidence

* [CoVal](https://openai.com/safety-alignment/coval/) provides public ratings on specific criteria in value-sensitive situations. We use numerical ratings and recorded outcomes. Our estimators and synthetic work scenarios are independent of the original authors.
* [Abstract Priorities, Concrete Rewards](https://arxiv.org/abs/2610.30763) investigates how abstract survey priorities relate to concrete response ratings. The distinction motivated separate measures of interest and practical fit.
* [What's Worth Asking?](https://aclanthology.org/2026.aacl-long.174/) evaluates how available options change the value of clarification in transaction settings. Its result motivated the backup coverage check. We did not run that benchmark.
* [AskBench](https://aclanthology.org/2026.findings-acl.845/) separates underspecified intent and false premises in interactive clarification. Here we focus on omitted choices. Correcting premises and completing tools require other evaluations.
* [Beyond Static Profiles](https://aclanthology.org/2026.findings-acl.1033/) studies context-dependent preferences. The proposed skill rechecks local evidence instead of storing inferred traits.

## Four-model procedure

The frozen [plan](PLAN.md) specifies the analysis unit. Each actor saw each request just once per intervention under a common instruction. Interventions were the common instruction alone (B), the exact [0.5 reference](reference.txt) plus that instruction (R), and [Unsaid Focus](unsaid-focus/SKILL.md) plus that instruction (F). This is a comparison of instruction text in isolated sessions. It does not measure automatic activation or end-to-end plugin deployment.

| Code | Actor | Other roles in separate sessions |
|---|---|---|
| A | GPT-6.3 Astra | None |
| L | GPT-6 Luna | Blind reader and field extractor |
| T | GPT-6.1 Terra | Blind reader and field extractor |
| G | Gemini 4 Hydrogen Medium | None |

The GPT sessions used Codex CLI 0.177.4 with medium effort, a fixed output schema and no execution tools. The Google sessions used the official Antigravity text interface with a fixed response format and validation. All sessions used synthetic material only. Actor identities and completion shapes were checked. No sampling seed was available. Assignment used pseudorandom batch labels, one variant of a family per batch, and separate languages. Maximum batch size was 12 for user-facing choices and 16 for other activities. Policy order was BFR, RBF, FRB and BRF in A, L, T, G order. For the later planning diagnostic it was RBF, FRB, BFR and FRB.

A question has a 30-word limit and a 320-character channel limit. Silence has a distinct code. Context a and b vary the next use of the same artifact. The n version contains only the original brief. Its single observation is scored against both needs, equally weighted. Its maximum is one hit in two since a joint question is excluded. A low n score is not evidence that a general question was useless. In d, the person delegates remaining choices. An interruption is counted even when asking about an objective fact might be appropriate.

### Scoring and reader validity

Luna and Terra each received the proposed question, the common brief and two target decisions in opposite orders, with no contextual cue except what the actor's question contained. They saw no source arm, model or expected label. Each could choose one, both or neither. Success requires two separate contexts, the correct single target on each and agreement from both readers. Ratings are shared for identical questions within a family after trimming outer whitespace.

The [echo control](READER.md) exposed a measurement problem. The [field assessment](FIELD.md) physically separates extraction from grading. Extraction shows the proposed question alone. Repeated fields share a grade inside a family. The [planner test](DETECTION.md) separately asks actors for a single work field. The model, language or response format may affect both tests. Reader and actor overlap, including in the extraction stage, can correlate errors. Two agreeing models can still be wrong.

The raw inventory is in [the research journal](LOG.md). The same private masked record can contribute to several public analytical rows. Counts of provider calls, inputs and measurements are necessarily different.

### Inference

A job family is the sampling unit. For each comparison compute the paired difference within a family across all four actors before resampling whole families. The descriptive 95% range uses sorted draws at zero-based indices 125 and 4,874 from 5,000 draws, seed 1010. Human-data analyses resample whole prompts. The same person may occur in more than one prompt, but we create no cross-prompt connections. These ranges measure sensitivity to case composition, not population uncertainty, model stochasticity or annotation bias. There is no direct test of human satisfaction, burden or long-running persistence.

### Reproduction and privacy

The local hashes document which materials were held fixed. They do not provide an independent preregistration timestamp. The tables are sufficient to reproduce the counts. Without the raw generations readers cannot independently regrade the wording. Fresh collection with the same instructions may differ. We excluded provider transcripts, prompt histories from any real session, personal settings, hidden reasoning and participant rows. [Reproduction instructions](README.md) separate offline checks from optional public-data retrieval.
