# How the research question changed

This is a retrospective map. Earlier reports have their own tasks, scoring and release boundaries. The totals below describe their own runs. They do not form a learning curve. Each observation led to a testable question for the next iteration.

## From detecting an ambiguity to identifying the missing decision

The deprecated IntentSift prototype explored whether a system could intervene before a mistaken action. Its original file-delivery qualification belongs to that prototype. Unsaid became the active project. In the early Unsaid diagnostic, a detector could receive credit for raising any uncertainty even if the task required a different one. An excellent detection score could coexist with an unusable result.

**Change in measurement.** Name the decisive missing information before grading. Require evidence of delivery following the reply. Separate missing facts from permissions, preferences and resolution by available sources. Keep older results intact.

## 0.2.0 · Why taking action matters

The [published diagnostics and item records](https://github.com/detasar/unsaid/blob/d8ffa5ee16312b64f7ebc3656ba18a37902107ef/eval/results/UNSAID_020_DIAGNOSTICS.md) used two conversation banks of 52 tasks, literature-derived cases and a separate action simulator. In the original confirmation results, the standalone skill changed completion from 49 to 50 on Astra, 23 to 45 on Luna and 51 to 49 on Terra. Skill plus local advice reached 22 on Luna. These are the historical report's numbers, with its original scoring. Its [preprint](https://github.com/detasar/unsaid/blob/d8ffa5ee16312b64f7ebc3656ba18a37902107ef/eval/results/unsaid-020.pdf) is an earlier project artifact.

**Competing explanations.** The advice could be harmful, a long mixed batch could fail, the output contract could admit blank answers, or the task might already be easy enough to leave no room to improve. An answer key can also be wrong. A single drop cannot identify its cause.

## 0.3.0 · Whose result is it?

The archived development study recovered 14 empty strings among Luna's original 52 responses in the advice condition. The schema permitted empty values. Six belonged to requests with no inserted advice. Repeat sessions with matched inputs failed to establish the same simple causal account. The study treated batching, inference variability and instruction interference as rival explanations.

The 0.3 design let the host inspect context and route the resulting observations through the user's saved policy. An earlier run on the reused objective bank with the corrected clock key reached 52/52, 44/52 and 51/52 for Astra, Luna and Terra under routing. Those are separate from this study's fresh 0.3 comparator runs. A previous 309-input replay gave 113, 113 and 108 recommended questions across sensitivity settings. Missing proposals could leave two thresholds effectively identical. Host trials also exposed the cost of making a model copy an opaque task identifier. Binding that identifier at server startup removed a source of cross-task mistakes.

**Evidence pointers.** The archived study, diagnosis and distributions remain separate. The hashes below identify the original local files without copying their working material. Their absence from this supplement limits independent verification of that historical narrative.

| Archived record | SHA-256 |
| --- | --- |
| 0.3 study | `b4a9e34647dca73f8df80a1361f908481b4b918b093e7e777c04a754835999ff` |
| Luna diagnosis | `30b75ed08439d65a30a156cbe90e22925bf7a7874cef3aeedf5ad1ff84fb8d3b` |
| 0.3 plugin | `f645de7f12a176b91c5b07557f8cba12551b5cc550fd3b1809a9181f841d10b7` |

## 0.4.0 · When does the missing choice change the work?

A factually complete answer can still disappoint the person receiving it. We therefore changed the unit of analysis to a pair of possible owners. Can each receive the work that suits their use? Can one result serve both when their preferences do not change the answer? And how much interruption does that require?

The design probes, rejection of the two-label candidate and compact comparison appear in [the log](LAB-NOTES.md). The [new results](RESULTS.md) preserve three sources of disagreement that a future manuscript must explain. The same question can be scored differently by a simulated respondent. The same answer can be scored differently when the judge sees the reply. The same model can behave differently in grouped and individual jobs.

## What remains unknown

None of the historical studies can estimate the prevalence of a real customer's unspoken preferences. They also cannot establish a reduction in work time or greater trust. A later manuscript should report the chronology with separate denominators and identify which interventions were abandoned. A prospective study should first measure how often a technically correct result needs substantial revision by its intended recipient.
