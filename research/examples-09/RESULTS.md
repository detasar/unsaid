# When a person can recognize a preference more easily than describe it

**Unsaid · Study 09 · 14–15 December 2026**

Suppose a conference organizer likes “14.30 · Sunum” better than “Sunum · 14.30”. We can try putting the time first on the closing session. Now imagine the second example also spells out the time in words. A vote for the first example could mean that the organizer prefers digits. We have lost the ability to tell which property should carry over.

This study tests that distinction on a new item. **The most useful pair changes one thing the owner actually cares about.** The harder problem is discovering that thing. We did not find a reason to show two examples on every request.

## When the priority question drew no words

The closest observed match to a person struggling to explain a preference was a simulation in which the open priority question received no usable words. This happened on 27 of 64 Luna responses, spanning 14 tasks. Four separate actors used the same replies, producing 108 evaluations. Terra gave words on all 64 requests, so there is no comparable subset for Terra. Silence can also mean uncertainty, indifference or simulator error.

| What the assistant can use | With optional comments | With choices alone |
|---|---:|---:|
| No reply, same initial draft | 52/108 | 52/108 |
| One sample to keep or change | 78/108 | 57/108 |
| Two samples varying one property | **84/108** | **77/108** |
| Two samples varying two properties | 68/108 | 60/108 |

The controlled pair improved 37 selections and harmed five relative to the silent choice. Against one sample with critique, it won 21 and lost 15. The net advantage over one sample was 5.6 percentage points, with a descriptive family interval from −12.0 to +23.1. A few extra words can make a single draft quite useful. When we removed all comments from the sample reactions, the pair retained 77 acceptances. The single sample retained 57.

This subgroup had already been defined in the [plan](PLAN.md). The sample answers were collected in independent contexts. They were never shown after an actual failed conversation. If the first question had a useful answer we could keep it, substituting the pair only for the empty replies. Replaying that rule gives 195/256 for Luna, compared with 163/256 using the priority question alone and 180/256 always using a pair. It would require 27 extra contacts per 64 owner situations. We cannot estimate willingness to accept a second turn from this replay.

## Primary test across all situations

We gave each simulated owner two past examples they had liked and two they had disliked. They received no verbal description of their preference. One person in a pair might care about format, the other about emphasis. Each of four actors then picked one of two new outputs with a different subject. Neither output could reproduce all properties of the original two-property comparison.

| One-turn policy | Terra responder /256 | Luna responder /256 | Words in Terra's 64 replies | Words in Luna's 64 replies |
|---|---:|---:|---:|---:|
| B · Silent | 128 | 128 | 0 | 0 |
| I · Ask for the single priority | **251** | 163 | 257 | 147 |
| S · One example plus critique | 192 | 176 | 115 | 111 |
| P · Two examples, one difference | 221 | **180** | 60 | 46 |
| D · Two examples, two differences | 128 | 159 | 0 | 46 |

The words column counts optional comments and excludes taps. Across the 16 tasks the single-example display contained 72 words. Each two-example display contained 139. A short reply can still cost reading time. No human effort or completion time was measured.

**The main promotion rule failed.** With Terra replying, P lost 35 cells and gained five relative to I. The difference was −11.7 points with a paired family interval of −18.4 to −4.7. P beat S by 11.3 points, interval +5.9 to +16.8. With Luna replying P gained 49 and lost 32 against I, a difference of +6.6 points with an interval from −1.2 to +14.1. Its advantage over S was 1.6 points, interval −9.4 to +11.7.

### Where the model mattered

Each entry gives acceptances out of 64. Within each responder column the order is **priority / one example / one-difference pair**. The last column uses the fixed tap diagnostic below.

| Actor | Terra replies | Luna replies | One-difference pair with truthful taps |
|---|---:|---:|---:|
| GPT-6.3 Astra | 64 / 48 / 56 | 41 / 43 / 46 | 48 |
| GPT-6 Luna | 61 / 48 / 53 | 40 / 42 / 44 | 45 |
| GPT-6.1 Terra | 63 / 48 / 55 | 43 / 45 / 44 | 47 |
| Gemini 4 Hydrogen Medium | 63 / 48 / 57 | 39 / 46 / 46 | 48 |

Terra replies gave P 105/128 English and 116/128 Turkish acceptances. Luna replies gave 96 and 84. The language sets used different tasks. Avoid inferring a language ranking.

## The failure mechanism

A difference can be visible yet uninformative. We set up two possible concerns in each task and made the controlled pair vary only one. Half the owners cared about that difference. The other half cared about an attribute that both examples shared.

| One-difference pair | Relevant contrast /128 | Irrelevant contrast /128 |
|---|---:|---:|
| Terra, optional comments | 124 | 97 |
| Luna, optional comments | 120 | 60 |
| Truthful reaction without words | 124 | 64 |

Terra identified all 32 relevant contrasts and all 32 ties or rejections. Luna recognized 30/32 relevant contrasts but matched just 11/32 off-topic reactions. A person picking something is weak evidence if the proposed difference does not capture the consequential choice. On reversing both kinds of pair, Terra preserved the same selection or abstention on 64/64 records in each condition. This one simulated responder cannot establish immunity to ordering effects.

In the **truthful tap diagnostic** the hidden rule supplied the reaction instead of a model. The four actors still chose the new work. With only a keep-or-change vote, a single example scored 128/256. The two-property comparison also scored 128/256. The controlled pair reached 188/256. These are mechanism checks. In this deliberately crossed design, a single sample or diagonal vote leaves two plausible owners who need opposite final answers. Equal weighting forces a 50% score from that vote alone. The informative pair can separate half the owners and yields no directional vote for the others. With silent fallback its ceiling is 192/256.

## Product decision

Keep the installed policy. Let a person describe the priority when that is easy. When they find it hard, show two tiny fragments if one consequential difference is apparent. When the person can readily edit a draft, a single preview may do. Keep the alternatives equally usable. Allow a correction, both, neither and a skip. Carry only the supported difference into a reversible preview. If the samples miss, do not record an inferred personal trait.

The crucial remaining gap is model-generated contrast quality. In [the independent writing check](WRITING.md), actors created their own examples. Two samples tied a single sample when comments were available. Making the pair more decisive did not improve transfer on the second set of tasks.

[Read the methods](METHODS.md) · [Reproduce the results](README.md) · [Review the process log](LOG.md)
