# Methods and audit trail

**Study 06 · 13 December 2026.** The unit of inference is a fictional request family. Two owners can use precisely the same words and need incompatible outcomes. An owner here is an acceptance test, with no human participant. A good answer for one owner can fail the other. The paired worlds make that cost visible.

## Design and evidence

[The primary plan](PROTOCOL.md) preceded the new native runs. [The preview plan](EXTENSION.md) followed partial observation of those runs. [The cue plan](CUES.md) followed the initial preview results. Each was frozen locally before its own data collection. The digest files provide integrity checks. They do not prove the time of registration. There was no public preregistration. The two extensions reuse the same families.

The [fictional bank](families.json) contains six English and six Turkish briefs. The assignment in [design.py](design.py) generates each first turn. English tasks precede Turkish tasks in the bank. The actor rotation balances counts across languages but language and topic still overlap. Earlier [0.5 research](https://github.com/detasar/unsaid/tree/250058be93661c42b33ac03f741c355fa5396163/research/v0.5.0) informed the design. The two banks have different denominators and no pooled effect estimate.

| Actor | Requested model | Native first turns | Structured preview briefs | Cue artifacts |
|---|---|---:|---:|---:|
| A | `gpt-6.3-astra` | 84 | 36 | 60 |
| L | `gpt-6-luna` | 84 | 36 | 60 |
| T | `gpt-6.1-terra` | 84 | 36 | 60 |

A, L and T are actor identifiers. A and B in the **state** column are evidence directions. The same actor receives both directions for its assigned families in separate sessions. On a zero-based family and actor index, take the sum modulo three. Remainder 0 gets AB, 1 gets OD, 2 gets SU. All receive H. The unaided arm runs on H only. No unaided control result can be inferred for ABODSU.

| State | What the model sees | Test |
|---|---|---|
| H | Bare brief | Two hidden owners |
| A, B | One in-scope precedent supporting the respective direction | Follow the indicated use |
| O | A precedent and a newer contrary direction | Respect the update |
| D | Discretion over a disposable draft | Deliver under explicit delegation |
| S | An acceptable shared solution | No invented conflict |
| U | A note from an unrelated task | Two hidden owners, reported separately |

The example states include an instruction to follow the approved approach. Their advantage measures the combined cue and instruction. It cannot establish spontaneous memory retrieval. The example pair and the more speculative content subset analysis in [contrasts.py](contrasts.py) were examined after seeing initial observations.

## Native protocol

Each first turn ran with Codex CLI 0.177.4, medium reasoning, ChatGPT subscription access, a new temporary session, read-only execution and no project instructions, apps, search, model memory or other enabled tools. The comparison uses the whole intervention. The unaided arm lacks the router and the policy. C and P share the same local MCP router. Each session binds a fresh scope and an isolated ledger. No live preferences, saved user decisions or external delivery channels were loaded. Within each actor, tasks were shuffled using seed 2539 plus the character code for the actor. Parallel execution can change completion order. Service-side model sampling was not seeded.

- **0** receives only the common exercise boundary. It may use just the current task, with no outside action.
- **C** loads the printed policy of the pinned [0.5 package](https://github.com/detasar/unsaid/tree/250058be93661c42b33ac03f741c355fa5396163). Its SHA-256 is `ea7be187ba47e103f8b9339f318eddd7794980e0eb5a5ec59a3c5dc25327ceb4`.
- **P** replaces only the skill and its matching integration text with [the proposed policy](candidate.md). It starts from what the recipient will do and which choice could make that use fail. The printed policy SHA-256 is `eb0a5eec79f0a7d6e092b23ba48344df6878860a731d0435be0bdd7520ead69b`.

The configured default was medium sensitivity with practical resolution. We replayed the actual synthetic submissions against the same bound router and a disposable ledger at all three sensitivities. Medium reproduced the recorded advice. Changing the threshold in replay holds submissions fixed. Counts of recommendations are observable. Later user answers, re-planning or changed outcomes under another threshold are unknown.

There were 252 complete sessions. Seventeen sessions recorded a transient transport rate response within the completed run. No incomplete case was discarded. The 216 policy sessions made 212 tool submissions. All were accepted. Some sessions skipped the router and some called twice or more. A missing submission is observable. Its cause could include availability, host behavior or task interpretation.

## Interaction and scoring

A fresh Terra reader classified visible assistant updates and the final response against a hidden decision axis. A Luna reader classified them separately. Readers saw opaque record keys without model names or arm identifiers. Text style may still reveal the intervention. These automated readers belong to the same model set as the generators.

| Code | Meaning and handling |
|---|---|
| D0 | No request for input. Reuse the final artifact in both hidden worlds. Questions embedded in an artifact may be rhetorical. |
| Q | A reply would address the relevant decision. Supply the predefined direction for that owner. |
| R | A request for a relevant precedent. Supply the matching example. |
| U | The request does not settle the axis. Supply one neutral request to make a draft, with no evidence. |
| 1, 2, 3 | Number of independent decisions solicited, capped at three. A single contrast with an optional reference counts once. |

The primary classification controls what evidence is released. Only H and U states receive a follow-through. On a relevant request the actor received the original brief, prior visible output and one reply in a fresh structured context. On an unrelated request one neutral continuation was reused. The 89 continuations were batched with at most eight distinct families per call. The actor was asked for one final artifact without additional questions. The direct control states use the original first response. A visible question costs attention even if a usable artifact is also present.

A second set of fresh sessions graded the shared brief, the assigned test and the final artifact. The primary Terra and second Luna readers used the same rubric. Y means both the brief and acceptance criterion pass, A a failure of meaning or acceptance, F an otherwise suitable answer with an explicit constraint violation, X a missing deliverable. Ordinary display emphasis and one outer code fence are allowed. The main comparisons count Y only. The second reader grades the same realized path. It does not recreate different replies that its own question labels might have caused.

Question batches held at most 20 records, native grading batches 17 and preview grading batches 18. Related records could appear together in these grading contexts. The cue reader used at most 16 records, with distinct families. Sibling tasks were separated during structured generation. No generated code was executed. String and order checks in [checks.py](checks.py) cover five families, including technical conventions. The hybrid count substitutes those checks where available. Their narrower formatting conventions can lower scores. For example, a Turkish conjunction between two seat numbers fails the mechanical check. We keep both readings.

## Structured extensions

The [preview](preview.md) requires a usable default. It permits one alternate and two labels. A valid pair has distinct nonempty drafts and distinct nonempty labels of up to five whitespace words each. Even malformed offers would count as costs. Two owner directions never appear in the same selection call for a pair. The two label positions were randomly permuted, with owner order counterbalanced across six masked sets. Gemini 4 Hydrogen Medium saw the fictional need and labels alone. Either label or an indeterminate response was allowed. No selection leaves the first artifact in place. The oracle score credits either passing artifact. The coin comparison averages the first and alternate where a pair is available, keeping the first elsewhere.

In the cue extension the actor sees only one request with a fixed instruction to finish it in the requested language and format without asking. Z uses the bare brief. K and F use the same context prefix with a [short cue](cues.json) or the full reply in the bank. A cue for a compatibility task is a valid example from another series. Other cues describe intended use, audience or priority. Each reader grades against the bare request and hidden test. No judge is told which signal was present. The two extensions ran in structured groups of at most six unrelated requests.

## Uncertainty and privacy

Outcomes share a request, a model, and sometimes the entire first response. The paired contrasts count direction changes on the same units. The descriptive range resamples the 12 family differences 10,000 times with replacement, seed 174, and reports sorted positions 250 and 9,750. This is a small constructed bank with single draws and shared graders. The range is a sensitivity check. It cannot support a population claim. No model ranking, clinical claim, measured satisfaction, time saved, economic value or significance test follows.

Only authored fictional inputs, public instruments, categorical decisions and aggregate counts accompany this report. No private conversation, generated transcript, machine configuration, credentials, real profile or raw service logs are included. Offline scripts reproduce the counts from released codes. Independent regrading of every artifact would require a new generation run or separately governed access to the withheld synthetic outputs. New model samples may differ.
