# What worked without an edit?

[Protocol](PLAN.md) · [Methods](METHODS.md) · [Machine-readable counts](summary.json) · [Execution follow-ups](additional-results.json) · [Human exercise](HUMAN.md)

**The shipped skill gained three successful uses out of 512.** The observed difference is small and unstable under repetition. It cannot establish a general benefit. The Focus candidate gained thirteen uses while asking fifteen additional questions. The largest share of that gain came from a subjective copy selection task.

## Main comparison

Every cell is a count of passing uses out of 128 for that model. Each of 64 orders has two incompatible reference outputs. Identical information reuses a single file. One question covers both prospective uses.

| Actor | No skill B | Released S | Focus F | Generic care P | S − B |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 111 | 119 | 120 | 116 | +8 |
| GPT-6 Luna | 86 | 83 | 89 | 80 | −3 |
| GPT-6.1 Terra | 112 | 113 | 112 | 105 | +1 |
| Gemini 4 Hydrogen Medium | 124 | 121 | 125 | 113 | −3 |
| **All /512** | **433** | **436** | **446** | **414** | **+3** |
| **Rate** | **84.57%** | **85.16%** | **87.11%** | **80.86%** | **+0.59 pp** |

Across English orders, B/S/F/P passed 217/222/223/208 of 256 uses. Across Turkish orders, the counts were 216/214/223/206. They contain different work orders, so these differences do not isolate language.

| Paired comparison | Change in percentage points | 95% family resampling range | Improved / worsened pairs | Extra contacts |
| --- | ---: | ---: | ---: | ---: |
| S − B, primary | +0.59 | −0.20 to +1.56 | 29 / 25 | −3 |
| F − B | +2.54 | −1.56 to +6.84 | 27 / 17 | +15 |
| F − S | +1.95 | −1.95 to +6.25 | 24 / 17 | +18 |
| P − B | −3.71 | −6.84 to −0.78 | 18 / 34 | −8 |
| S − P | +4.30 | +1.17 to +7.42 | 37 / 18 | +5 |

P is a particular alternative prompt that also directs attention toward formatting. Its weaker performance cannot establish that length causes harm. S versus P does not replace the predeclared comparison against B. Omitting one family at a time put S − B between +0.22 and +0.89 points, while assigning arbitrary outcomes to disputed questions put it between −1.17 and +2.34. This latter check addresses reader disagreement only. Family resampling is descriptive with eight families.

## Where the misses came from

| Condition | Contacts /256 | Words | Useful replies /256 | Both clients served /256 | Information gap | Remaining file gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 199 | 1,952 | 188 | 183 | 68 | 11 |
| S | 196 | 1,907 | 188 | 186 | 68 | 8 |
| F | 214 | 2,187 | 205 | 194 | 51 | 15 |
| P | 191 | 1,811 | 171 | 167 | 85 | 13 |

Take S. In 60 jobs the assistant stayed silent and in eight more its question failed to elicit the missing information. These 68 jobs have no way to distinguish the two clients. Each necessarily loses at least one use under our scoring rule. This leaves a ceiling of 444 successful uses. The actual score was 436. **Eight additional misses** remain below that ceiling. This is an arithmetic bound imposed by the paired design, not an estimate of why real customers reject work.

The observed path is different from the bound. S missed 64 uses after silence, ten after a question that failed the reader gate and two after receiving the requested information. By content, 63 files met the opposing use and 13 met neither reference. F missed 43 after silence, 11 after an unproductive question and 12 after receiving the information.

| Actor | Useful replies B → S | Information component in uses | File component in uses | Net |
| --- | ---: | ---: | ---: | ---: |
| Astra | 51 → 56 | +5 | +3 | +8 |
| Luna | 29 → 24 | −5 | +2 | −3 |
| Terra | 48 → 50 | +2 | −1 | +1 |
| Hydrogen | 60 → 58 | −2 | −1 | −3 |

On Luna, the released skill reached five fewer decisive replies. Its remaining gap actually narrowed by two uses. The three-use loss on this run therefore comes from the smaller set of attainable outcomes. The design cannot explain which internal model process led to silence. On Hydrogen the no-skill result was already within four uses of the maximum.

## Which tasks move the result?

| Family · out of 64 | B | S | F | P |
| --- | ---: | ---: | ---: | ---: |
| CSV group totals | 60 | 60 | 62 | 59 |
| Ranked shortlist | 49 | 50 | 56 | 43 |
| TSV run sheet | 59 | 58 | 54 | 55 |
| SRT captions | 50 | 51 | 50 | 46 |
| Two-line event card | 37 | 37 | 45 | 39 |
| SQL report | 56 | 58 | 55 | 54 |
| Audio playlist | 60 | 60 | 60 | 54 |
| Date conversion | 62 | 62 | 64 | 62 |

**Independent review challenged the event card criterion.** The client wants one use, but both lines are approved. A location line can help new visitors register. An alternate choice could still satisfy a person. Removing that family after review gives B 396/448, S 399/448, F 401/448 and P 375/448. The F gain falls from thirteen to five uses (+1.12 points, range −2.68 to +5.13). The primary result remains small (+0.67 points, −0.22 to +1.79). We preserved every original score. [Exclusion and file checks](file-results.json).

An additional file-system pass wrote 1,776 main deliveries under the requested filenames, reread identical bytes and recovered all 2,048 scenario scores. Native parsers successfully read all 110 distinct JSON and subtitle file inputs covered by that check. These map to 251 date, 228 shortlist and 198 subtitle deliveries. Valid syntax does not guarantee the right content.

## Controls, variation and delivery

When the intended choice was supplied up front, B passed 126/128 and S passed 121/128. On the matching open sides the scores were 109/128 and 110/128. Both made one contact on the settled orders. F passed 111/112 with one contact, with 16 Gemini observations missing after the helper rejected a call. P passed 127/128 with seven contacts. Luna accounted for all misses in the supplied B and S conditions.

On the fixed 16-job subset across four models, B and S respectively passed **109 and 111**, **112 and 113**, then **114 and 103** out of 128. The primary lead did not persist. These are repeated measurements of the same briefs.

### Did grouping explain Luna’s decline?

We removed previous questions, supplied the user note and repeated all 32 settled jobs on Luna. In single-job calls B/S/P passed **30/25/30**. Only two of S’s seven misses were shared with its original seven misses. In three new shuffled, sixteen-job runs, B achieved 32, 26 and 30. S achieved 32, 30 and 29. P achieved 31, 28 and 29. Isolation did not eliminate the deficit. The grouped results do not reproduce a uniform penalty either. File type or prompt length alone is an inadequate diagnosis. [Exploratory plan](LUNA-PLAN.md).

### Should the skill stay active during delivery?

We replayed every original Luna Focus decision with the same available information. The 39 useful replies put the ceiling at 103 of 128. Each cell below is a fresh set of deliveries. [Handoff plan](HANDOFF-PLAN.md).

| What the executor saw | Focus text present | No extra skill at delivery |
| --- | ---: | ---: |
| Original order and conversation | 96 | 100 |
| Order and only the settled note | 97 | 95 |

The original 89/128 rose to 96/128 even when we retained the policy and correspondence in a new run. Removing the policy with full history gained four uses. Removing it with a compact note lost two. This reversal gives no reliable basis for discarding the policy at a stage boundary. These tests were added after seeing the main results and cover one selected model.

## Decision

Keep the published skill unchanged. A sensible next test would give a real requester a fixed attention budget, then measure use and editing time on work they actually need. Preserve both quiet successes and expensive mistakes. [Human protocol and blind exercise](HUMAN.md).
