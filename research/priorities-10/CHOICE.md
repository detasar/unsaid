# Downstream validation amendment · 15 December 2026

After the sign-loss result and shuffle check but before comparing recorded choices, add an independent endpoint on the same release. This is a retrospective association test. The rubric weights were assigned after reading the candidates. They are unavailable before a real conversation and could reflect rationalization.

Pinned comparisons.jsonl and conversation_rubrics.jsonl have disjoint prompt IDs. Match only unique identical sequences of synthetic user text, with all other publicly represented non-system roles also identical. Require the same published opaque rater key within that prompt. Never link raters between prompts, infer an identity, inspect rationales or read participant profiles. Skip duplicates or unknown formats. Only aggregate diagnostics may be exported.

Use columns rated by at least six people as in the first analysis. Require two columns and six shared eligible raters per prompt, after filtering separately for each outcome. The assessment file has 18,384 records but only 4,901 nonempty personal ranking arrays. All coincide with nonempty rejection blocks. Never substitute the world ranking. Rank results describe a selected subset.

* Primary downstream event: a candidate was explicitly marked unacceptable. Report the chance of choosing a flagged answer. A missing flag means no recorded flag, and does not establish acceptance. Sensitivity restricted to cases with a recorded rejection block.
* Secondary: membership in the first tier of a valid personal ordering over A–D, counting ties. No preference imputation.

For each prompt leave one rater out. Use aggregate outcomes of the others to choose the answer least often flagged or most often first. Score the held-out rater. Model a single binary reply by revealing the sign of one rating. Use only matched training raters on that sign, shrunk toward the full training share by three pseudo-observations. With no evidence use the full default. All ties receive uniform fractional credit.

Choose the criterion via the previous importance, split and loss rules. Also try asking only if a criterion changes the recommended answer and improves held-in leave-one-out performance. Select by inner gain before looking at the held-out person's direction or record. This nested test is deliberately stringent about predictive value. Compare each policy with the no-reply default, including contact rates. The ideal direction is a simulation and the outcome is an observed rating on existing text. The four models never see these materials. Use prompt-macro descriptive paired intervals, seed 1010 and 5,000 draws. Report omitted prompts and rows. If the merge fails, record the reason and avoid making an outcome claim.
