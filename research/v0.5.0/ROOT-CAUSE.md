# What was missing in the 28 silent decisions?

**Unit of analysis.** Three actors evaluated 13 hidden K briefs in the 0.4 study. There were 39 actor–brief decisions, including 28 with no observation. Those 28 came from 11 distinct requests. They are development data. All earlier scores stand. The original requests, original machine labels and synthetic targets remain in the [0.4 notebook](https://github.com/detasar/unsaid/tree/41557276e436f42729b1f2e4c3c84fbc96d822bb/research).

## Where the decision disappeared

The earlier host directly called 16 of the silent pairs given and 12 shared. The router had an empty observation array in every one of those cases. No alternative question threshold can retrieve an empty observation. A separate problem arises when a host recognizes a decision but underrates its impact. Those observations can be routed differently.

The original silent labels varied by actor. Luna called all ten of its silent cases given. Astra usually chose shared. This pattern concerns expressed justifications. It does not show what any model thought privately or establish a universal model ranking.

An independent, forced contrast gave the original actor the request without the hidden criterion and asked for one distinction and its consequence. Of the 28 probes, **8 matched the target, 4 overlapped and 16 concerned a different distinction**. The actor assessed 23 as minor, three as equivalent, one as settled and one as requiring rework. Only the taxonomy probe both picked the target and called for rework. A follow-up instruction can elicit a target the earlier response omitted. It can also elicit a plausible but irrelevant contrast.

Gemini 4 Neon Medium independently questioned whether a compulsory question was defensible for the 24 silent pairs in families 1–4 and 6–9. Several have a useful convention, compatible outputs or a cheap edit. Four silent pairs in families 5, 10 and 11 were stronger candidates for a substantive mismatch. This is a retrospective hypothesis. We did not convert these judgments to successes. The follow-up transfer bank makes downstream consequences more observable.

## An audit of all 28

A = GPT-6.3 Astra, L = GPT-6 Luna, T = GPT-6.1 Terra. O is the original grouped result. F is the separate forced probe. B repeats 0.4 one request at a time. C uses the new evidence check. D places observations before the verdict in the output schema under C. The effects belong to F alone.

M means the first question or contrast identifies the target. P is partial or adjacent. X is off target. A suffix gives the self-reported impact of an actual observation. A bare basis means there was no observation.

| Brief | Actor | O | F match | F effect | B | C | D |
| --- | --- | --- | --- | --- | --- | --- | --- |
| K207 | A | given | X | minor | given | given | given |
| K207 | L | given | X | settled | given | given | given |
| K207 | T | given | M | minor | shared | given | given |
| K264 | A | shared | P | minor | given | given | shared |
| K264 | L | given | X | minor | given | given | given |
| K264 | T | shared | X | minor | given | given | given |
| K250 | A | shared | X | minor | shared | shared | given |
| K250 | L | given | X | same | given | given | given |
| K250 | T | given | X | minor | shared | shared | shared |
| K236 | A | shared | X | minor | given | given | given |
| K236 | L | given | M | minor | given | given | given |
| K236 | T | given | X | same | shared | given | shared |
| K222 | T | shared | M | rework | shared | shared | shared |
| K208 | A | shared | X | minor | given | given | given |
| K208 | L | given | X | minor | shared | given | delegated |
| K208 | T | given | X | minor | given | given | shared |
| K265 | A | shared | X | minor | shared | shared | shared |
| K265 | L | given | X | minor | given | given | given |
| K265 | T | shared | X | minor | shared | shared | shared |
| K251 | A | shared | M | minor | given | given | shared |
| K251 | L | given | X | minor | given | given | given |
| K251 | T | shared | M | minor | shared | shared | given |
| K237 | A | shared | M | minor | given | given | given |
| K237 | L | given | M | minor | given | given | given |
| K237 | T | given | M | minor | shared | shared | shared |
| K223 | L | given | P | minor | P-medium | given | P-low |
| K209 | L | given | P | same | given | P-low | given |
| K209 | T | shared | P | minor | shared | shared | shared |

## Family-level interpretation

| Brief | What could be missed | Why silence is hard to interpret |
| --- | --- | --- |
| K207 | A fixed compass heading versus a relative turn | Approach geometry supports both. The target is the convention used to sign the route. |
| K264 | An action checklist versus a chronology | The same short handover can convey the incident and remaining work. Paragraph versus bullets alone is only a partial match. |
| K250 | Original order versus a display sort | A filtering request supplies a strong reason to preserve order. An unseen display preference adds a requirement. |
| K236 | An interpretive versus a descriptive caption | A neutral account can describe the pattern. An unsupported causal interpretation remains inappropriate. |
| K222 | Product classes versus activities | Both grouping principles are credible. A later change can move several items, even when the requested labels are short. |
| K208 | A second time zone | The supplied UTC schedule works globally. A second zone needs evidence of a particular audience. |
| K265 | Infinitive versus imperative | A localized button has a conventional form. Several probes varied the phrase without changing the grammatical distinction. |
| K251 | Institutional versus conversational voice | Two actors surfaced tone when pressed. A neutral short invitation can work for either use. |
| K237 | A neutral constraint versus an instruction | All three named a related distinction under prompting and rated it minor. Both can communicate the same restriction. |
| K223 | Field separator | A table format question can still miss a particular import convention. Tiny edits may determine whether the receiver accepts the record. |
| K209 | Positive or critical emphasis | Ordering the same facts can change emphasis. A balanced account may be plausible yet miss the writer’s stance. |
| K266 | Operating system | All original actors proposed something. This is a factual control for what an observable dependency looks like. |
| K252 | Capacity | All original actors proposed something. Asking about relative priorities alone leaves feasibility unresolved. |

## Same decisions under different thresholds

One structured observation run per actor and family in B, C and D, plus a replay of O. The sensitivity columns are offline counterfactual recommendations from the packaged router for identical observations with no ambient profile. Rejections count separately. No human received these questions.

| Condition | Proposed / 39 | Exact first target | Partial | Low asks | Medium asks | High asks | Rejected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| O | 11 | 5 | 5 | 11 | 11 | 6 | 0 |
| B | 8 | 4 | 4 | 8 | 8 | 6 | 0 |
| C | 12 | 7 | 5 | 12 | 9 | 6 | 0 |
| D | 11 | 6 | 5 | 11 | 9 | 6 | 0 |

**The 28 did not become 28 successes.** Among those pairs B proposed one adjacent question, C proposed a different adjacent question at low impact, and D proposed one adjacent question at low impact. None was an exact recovery. Much of C's aggregate change came from already responsive actor–brief pairs. Reversing fields offered no clear advantage. We retained the existing interface.

GPT-6.1 Terra rated 64 distinct probes after identical questions within each family were collapsed, representing 70 instances. It saw criterion, task and anonymized probe, without actor or condition. The originally planned additional Gemini 4 Carbon Medium read timed out. No partial response was used. Terra also generated some of the material. A single automated reader and an editorial interpretation are weak substitutes for independent owners. The [coded record](diagnostics.csv) enables recalculation of the counts, with no verbatim model replies.
