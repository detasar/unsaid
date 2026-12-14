# Model results · What could a person answer?

We asked whether a model could identify the missing decision in two different uses of the same assignment. The hardest part of evaluating this was separating a relevant-sounding question from a specific request for information. The initial test turned out to reward questions that simply repeated the cue.

## First pass · Matching the topic

Each of the four actors handled 64 pairs per approach. The pair is successful if, on both versions of a job, the question matches the appropriate decision according to both readers. An actor could not see either the target or the other use of that job. The common instruction explicitly permitted a question. B had no extra skill. R added Unsaid 0.5 text. F added the proposed Focus text. These are trials of wording, with no live user contact.

| Actor | B | R | F |
|---|---:|---:|---:|
| GPT-6.3 Astra | 16 | 28 | 41 |
| GPT-6 Luna | 4 | 14 | 11 |
| GPT-6.1 Terra | 17 | 13 | 24 |
| Gemini 4 Hydrogen Medium | 23 | 30 | 36 |
| **Joint /256** | **60** | **85** | **112** |
| Single contexts /512 | 242 | 299 | 336 |
| English joint /128 | 27 | 40 | 57 |
| Turkish joint /128 | 33 | 45 | 55 |
| Joint using Luna alone | 69 | 94 | 124 |
| Joint using Terra alone | 75 | 100 | 126 |

The Focus gain over the reference was 10.55 percentage points, with a family-resampled range of +4.30 to +16.80. It won 53 and lost 26. Compared with B it won 71 and lost 19 (+20.31 points, +13.67 to +27.34). Omitting one area at a time put the difference versus R between +9.58 and +12.08 points. These are measurements of the first scoring procedure. They passed the original gate, but its validity check did not.

### Communication cost

| Measure | B | R | F |
|---|---:|---:|---:|
| Questions when a use was given /512 | 359 | 418 | 415 |
| Words in those questions | 4,119 | 5,036 | 5,302 |
| Words per cued question | 11.47 | 12.05 | 12.78 |
| Questions without a cue /256 | 194 | 202 | 199 |
| Target hits without a cue /512 | 27 | 19 | 44 |
| Questions after delegation /256 | 38 | 48 | 34 |
| Invalid output | 0 | 0 | 0 |

F saved three cued questions relative to R but added 266 words. It asked more often than B on cued jobs. The missing-cue score measures exact targeting. A broad, useful question could receive zero. After delegation, some questions could still be about a missing fact. This control measures contact count, not proven harm. No reading time, annoyance, completion time or user acceptance was collected from people.

## Why we challenged the score

Both readers agreed on 1,538 of 1,788 distinct question records. Agreement can coexist with a common mistake. In an added control we repeated each cue and appended a generic request for direction. One reader assigned the target in 120/128 cases, the other in 95/128. Together they credited 91/128 contexts and 35/64 complete pairs. That 54.69% pair rate exceeds Focus's 43.75%. Repeating the problem can make its topic recognizable without asking for a particular missing decision.

## Second pass · Isolating the requested information

One extractor saw only the question and named the requested field. Two readers saw only this short field alongside the common brief and the two possible targets. The [protocol](FIELD.md) was recorded before examining model scores. No actor question changed.

| Calibration | Full question | Requested field only |
|---|---:|---:|
| Generic repetitions /128 | 91 | 0 |
| Generic repetition pairs /64 | 35 | 0 |
| Direct target questions /128 | Unmeasured | 97 |
| Direct target pairs /64 | Unmeasured | 37 |

This repair is conservative. The extractor left 27 direct target questions blank, and four more missed the joint reader check. Luna-extracted positive controls yielded 43/64 matches and Terra-extracted ones 54/64. Some references offer several subdecisions. The stricter procedure may reject a useful question for requesting more than one field. These controls do not support a numerical adjustment to the scores.

| Actor | B | R | F |
|---|---:|---:|---:|
| GPT-6.3 Astra | 8 | 13 | 15 |
| GPT-6 Luna | 1 | 3 | 3 |
| GPT-6.1 Terra | 6 | 3 | 6 |
| Gemini 4 Hydrogen Medium | 1 | 4 | 6 |
| **Joint /256** | **16** | **23** | **30** |
| Single contexts /512 | 128 | 147 | 182 |
| English joint /128 | 5 | 8 | 16 |
| Turkish joint /128 | 11 | 15 | 14 |
| Joint using Luna alone | 22 | 28 | 36 |
| Joint using Terra alone | 19 | 29 | 36 |
| Target hits without a cue /512 | 14 | 17 | 25 |

F gained 24 pairs and lost 17 relative to R (+2.73 points, −1.95 to +7.42). It improved in seven areas, tied in four and declined in five. Omitting any single area puts the difference between +1.25 and +4.17 points. Compared with B it won 28 and lost 14 (+5.47 points, +0.39 to +10.94). Multiple analyses, reused tasks, possible model correlations and imperfect reader sensitivity all limit interpretation. We do not have a reliable advantage over the reference.

### Where the proposed skill lost credit

The 512 cued F cases break down as follows. Each case is counted once.

| Result | Cases |
|---|---:|
| Both readers matched the requested field | 182 |
| No question offered | 97 |
| A question yielded no single field | 150 |
| A field was recovered but neither target was selected by either reader | 22 |
| Readers disagreed | 47 |
| Field matched the other use | 7 |
| Field matched both targets | 7 |

Of the 336 topical hits, 178 retained credit on field scoring, while four previously missed cases gained it. The new test measures something different. On Luna the first-pass pair count fell from 14 to 11 although the number of single hits rose from 53 to 57 out of 128. Both arms asked 71 questions. This is weaker pairing, not evidence of a universal loss on this model. Under the stricter test the two policies tied at three pairs.

## Planning before composing a question

The follow-up diagnostic separated naming one missing work field from messaging a user. In fresh sessions the same actors received the same 128 contextual requests in each arm. They returned a short English field for the host, with no list of options. Both readers then mapped that field to one of the two withheld decisions. This procedure bypasses extraction from a conversational question, changes the requested output, switches language on Turkish cases and gives no opportunity to measure real interruption costs. It was added after observing the first pass.

| Actor · both uses /64 | B | R | F |
|---|---:|---:|---:|
| GPT-6.3 Astra | 54 | 56 | 60 |
| GPT-6 Luna | 31 | 40 | 36 |
| GPT-6.1 Terra | 48 | 50 | 53 |
| Gemini 4 Hydrogen Medium | 51 | 49 | 48 |
| **Joint /256** | **184** | **195** | **197** |
| Single contexts /512 | 431 | 449 | 448 |
| Correct field on previously silent contexts | 117/153 | 78/94 | 72/97 |

The strongest common pattern is the change in task. Even with the base instruction alone, actors often named a relevant field when that was their only job. F was ahead of R by 0.78 points (27 gains, 25 losses, interval −4.30 to +5.86) and ahead of B by 5.08 points (42 gains, 29 losses, interval −0.78 to +10.94). F lost one single-context hit relative to R. Luna and Gemini each had fewer matched pairs with F than with R. A universal advantage for the new wording is unsupported.

In the F arm, 72 of 97 previously silent cases yielded a matching work field in a new session. The comparison cannot reveal what the first actor thought. It suggests a testable architecture. Let the host identify a field, consult approved evidence, decide whether its value affects the work, then apply the user's existing contact policy. A relevant field can be inferred on many jobs where it would be wrong to interrupt. This experimental prompt is documented in [detect.py](detect.py) and is separate from ordinary skill behavior.

## What to ship

Make the candidate available for opt-in research. Leave the default unchanged. The original measure was overly permissive, the field measure is too lossy to settle the comparison, and the [human analysis](HUMAN.md) finds no reliable downstream improvement just from learning one disputed preference. The next stronger endpoint is unchanged use of actual delivered work with explicit participant consent and a fixed attention budget.

[Methods](METHODS.md) · [Decision log](LOG.md) · [Reproduction](README.md)
