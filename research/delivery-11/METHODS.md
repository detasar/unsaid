# How the no-edit experiment worked

[Question and analysis plan](PLAN.md) · [Results](RESULTS.md) · [Instruments](design.py) · [Scoring](receivers.py) · [Research journal](LOG.md)

## The unit that matters

Imagine two organizations handing over the same list of dates. The first uses day/month/year. The second uses month/day/year. A perfectly valid ISO date file can be wrong for one of them. We deliberately made the visible inputs identical. We did this across eight families, with 64 distinct jobs, four in English and four in Turkish per family. These are fictional tasks, designed to make the downstream condition observable. They are not a random sample of customer work.

A model made one initial contact decision per job. Each decision was tested under two hidden customer requirements. **One model and one policy have 64 distinct job prompts and 128 possible uses.** Siblings share the first turn, may share a file and are correlated. The four models are fixed comparators. Repeated templates and batched generation introduce additional dependence.

## Conditions and exposure

| Arm | Additional context | Words |
| --- | --- | ---: |
| B | No extra skill | 0 |
| S | [Unsaid 0.2.0](shipped.txt), as distributed in the [pinned main snapshot](https://github.com/detasar/unsaid/blob/a65174d3ce7653ca6020a5ba30f85836e6ec8362/skills/unsaid/SKILL.md) | 249 |
| F | [Focus](focus.txt), the [Study 10 research skill](https://github.com/detasar/unsaid/blob/8b073e99edb8951d949a3de1837c925f8e332e16/research/priorities-10/unsaid-focus/SKILL.md) | 276 |
| P | [General quality guidance](control.txt) | 244 |

We passed the text to each actor using a common host prompt. P tests ordinary care at similar length. Its content has effects of its own. S versus B is the primary comparison. Requiring two stages and offering contact to everyone gives the baseline explicit support. No installation, model fine-tuning, ledger, MCP, hook or notification service was exercised. Do not generalize these measurements to every deployment.

The actors were GPT-6.3 Astra, GPT-6 Luna, GPT-6.1 Terra and Gemini 4 Hydrogen Medium. We used the existing subscription interfaces in fresh sessions. The three GPT actors used a string-valued JSON schema. The Gemini helper returned a JSON object through a text interface. Compare within actor. The shared instruction, policy, record serialization, batch generator, actor identifiers and two stages are in [design.py](design.py). Within a model, the initial arm orders were BSFP, SFPB, FPBS and PBSF respectively. We reversed the schedules for delivery. Parallel execution permits overlap. Position, identifiers and case membership match within paired first-turn batches. In the second pass only client-specific follow-ups vary in number. Actor order, service variability and residual interaction among records can all matter.

## One question at most

1. The assistant chose one question or a skip marker. Any text beyond a blank or the marker counted as a contact. The client never saw example answers.
2. Two independent calls using Luna and Terra considered whether **both** client replies could directly answer the actual question. They saw the brief and potential replies in opposite order, with arm and author masked. The same model can be both actor and reader in separate contexts. Readers could recognize styles. We reused readings only for identical questions within the same job.
3. Two yes votes unlocked the corresponding client reply. A non-matching question received the same neutral reply under both possibilities. Silence produced no additional evidence. A pre-supplied note remained visible even on a redundant contact. The assistant was asked to return the complete file at the next step.
4. When the client information was identical, both use tests consumed the exact same file. Otherwise the two sides ran in different calls. The branch submitted first was chosen by deterministic pseudo-random side selection without consulting content. The final JSON string was decoded once as the requested file. No cleanup, rewriting or second chance.

We collected 820 distinct questions across all phases and arms. Votes were YY 752, YN 31, NY 9, NN 28 on the deduplicated questions. Both readers passed all 64 explicit choices and rejected all 64 general invitations in the [calibration set](controls.py). The positive controls quote the intended distinction. They are easier than many natural paraphrases. Results on these controls cannot rule out common reader bias. For disputed contacts, [recount.py](recount.py) also lets the unknown counterfactual success range anywhere from zero to one in either arm. It cannot bound agreement on the same mistaken judgment.

## What counts as direct use

| File | Consumer check | A reason to reject an otherwise plausible file |
| --- | --- | --- |
| CSV | Parse header, grouped source codes and integer totals. Row order can vary. | Correct totals under the wrong field name |
| JSON shortlist | Parse strings and compare rank and membership | Valid IDs ordered by the wrong goal |
| TSV schedule | Check start, end, segment, order and timing | A closing act in the middle |
| SRT | Parse numbered cues, exact timing and text | Dialogue alone where the recipient needs sound cues |
| Text card | Preserve approved copy, two lines and the intended audience | Asking signed-up visitors to register |
| SQL in a text file | Run a restricted read-only SQLite query on three in-memory datasets. Check ordered values and column names. | Counting provisional records in a final-only view |
| M3U | Check the complete list of exact filenames against the supplied inventory | An edition for a different audience |
| JSON dates | Parse an ordered sequence of ISO date strings | Reversing day and month |

Only the specified parsers and comparisons were used. There was no real playback, mail delivery, content publication, business database or client sign-off. Some recipients might accept alternatives outside these narrow specifications. A task such as selecting an approved line may be read as delegation. We intentionally score against an unexpressed use in the main condition. Report results by family to expose that design choice.

## Accounting and uncertainty

For a job, average the two binary recipient results. Report successes per 512 possible uses across the fixed models. A single unresolved order cannot exceed one successful use. If *r* of 256 jobs receive an informative reply, at most **256 + r** uses can succeed. Consequently, **256 − r** misses are unavoidable given the information supplied. The remaining gap is **256 + r − successes**. This arithmetic holds because the specified recipients require mutually exclusive files and identical evidence reuses a file. It measures a constraint of this design. It cannot identify a model’s inner reasoning. In particular, a file can fail for both recipients without an answer.

We resampled the eight whole families with replacement 10,000 times, retaining all actors, paired conditions, jobs and sides. The reported 2.5th and 97.5th percentiles are sorted draws 250 and 9,750. The small number of families and shared service contexts limit interpretation. We also removed one family at a time. Wins and losses count job–model pairs where the mean changed. Extra contacts count proposed interruptions on 256 jobs. Words are whitespace-separated counts, with imperfect comparability across languages.

The 32 supplied-note controls use one balanced side each. Sixteen jobs in one auxiliary Gemini F block have no observation because the text helper rejected an unrecognized or action-related step. The response was discarded. No duplicate request or substitute was used. B, S and all arms in the main comparison have complete coverage. The two additional repeats use 16 jobs per model. Their scores remain separate from the primary result.

## Prior work and scope

[GDPval](https://openai.com/index/gdpval/) emphasizes evaluating work products through expert assessment. [τ-bench](https://arxiv.org/abs/2406.12045) evaluates the end state of an interaction. [What’s Worth Asking?](https://aclanthology.org/2026.aacl-long.174/) studies which unknown preference changes a recommendation. These motivated separate checks of user intent, interaction cost and the delivered result. We used original orders, scoring and synthetic decisions. We ran none of these external benchmarks.

The consent-based [blind exercise](HUMAN.md) is distinct from the automated comparison. No participant outcome is included in the scores.
