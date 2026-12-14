# When knowing a preference leaves the answer unchanged

**The least predictable preference need not decide which answer a person keeps.** We tested those two ideas separately using published [CoVal](https://openai.com/safety-alignment/coval/) ratings. People in the original study evaluated responses to synthetic prompts. We did not recruit participants or collect customer data. The model experiment uses entirely different, fictional requests.

## 1 · Which disagreement could one answer remove?

Consider a proposal that most people would insist must be accurate. If almost everyone agrees, do the accuracy work. A smaller choice, such as whether to give a recommendation, can be more useful to clarify if reasonable people want opposite things.

We read 986 CoVal-full rubrics. Nine lacked two criteria meeting the six-rater requirement. The other 977 contributed 5,525 criteria, 15,917 rater–prompt pairs and 89,867 signed ratings. Raters could assign positive weight to behavior they wanted or negative weight to behavior they wanted avoided. We held out each rater in turn. The other raters' summed direction set a provisional choice per criterion. A wrong direction cost the magnitude of the held-out rating, a tie half that amount. This treats ordinal ratings as costs for a diagnostic.

Of 5,525 criteria, 4,394 received both signs. At least one such split appeared in 976 prompts. These were deliberately contested situations. This prevalence provides no estimate for daily assistant requests.

| How one criterion was selected | Mean cost avoided | Share of default cost | Share if each error costs one |
|---|---:|---:|---:|
| Highest average absolute importance | 0.529 | 9.83% | 9.36% |
| Random criterion | 0.949 | 17.62% | 17.63% |
| Most even split of signs | 1.910 | 35.48% | 34.43% |
| Highest estimated cost of a wrong default | 1.888 | 35.07% | 33.26% |
| Perfect hindsight about the held-out person | 3.560 | 66.13% | 58.32% |

The denominator is 5.384 mean cost units across all criteria. Each rule gets the person's true direction on **one** criterion at no cost. No text was interpreted. The weighted rule beat importance by 1.359 units (paired prompt interval 1.259 to 1.462) and trailed the simpler sign split by 0.022 (−0.074 to +0.031). In the unit-loss sensitivity the split led the weighted rule by 0.013 (0.004 to 0.023). Asking only when estimated loss is nonzero would still initiate contact 99.77% of the time. This would make a poor interruption rule.

### How much survives when the context is broken?

We shuffled entire columns among prompts with the same number of shared raters and permuted the people separately inside each column. In 100 repeats, the split advantage over importance averaged 1.288 units, compared with 1.381 originally. About **93.3% of the numerical gap survived**. Equal weighting per rater–prompt pair gave 1.379 on the original data. Much of the result is consistent with the structure of the ratings. We cannot attribute it to understanding the prompt.

## 2 · Did a real choice change for the better?

We looked for preferences recorded about four existing responses. A score that predicts the sign of a rating may have no power to identify a better response.

The two pinned files have different prompt identifiers. We required a unique exact match on the full synthetic exchange after normalizing only the first wrapper role. All content, including this wrapper, had to agree. This matched 965 prompts. We then required the published pseudonymous key within each prompt, sufficient shared criteria and at least six eligible raters. No cross-prompt histories were constructed.

The assessment file has 18,384 entries. Only 4,901 have an explicit personal ranking array. These coincide with the presence of an explicit rejection assessment, including cases with no flagged candidate. Among 952 aligned prompts with sufficient shared ratings, **673 had no rejection block for anyone**. Restricting to the 279 with actual assessment blocks leaves 3,335 rater–prompt observations. Of these, 2,247 flagged at least one response and 1,088 had no flag. Rely on this subset for interpretation. It is selected and may differ materially from the rest.

For each endpoint we chose the strongest default among the other raters. The hypothetical signal reveals only one sign. We recomputed the recommendation from people on that side, adding three pseudo-observations at the overall training proportions. Ties are averaged. The nested method asks only if a split changes the recommendation and improves inner leave-one-out accuracy on the training raters. The held-out person never influences selection of the criterion.

| Retrospective rule | Flagged answer ↓ | Personal top tier ↑ | Changed top-tier decision |
|---|---:|---:|---:|
| No reply | **11.94%** | 57.76% | 0% |
| Importance | 12.09% | 58.00% | 8.08% |
| Sign split | 12.08% | 57.16% | 17.83% |
| Estimated loss | 12.30% | 57.60% | 17.13% |
| Nested | 12.14% | 57.56% | 12.36% |

The nested rule used a hypothetical reply for 8.10% of rejection predictions and 23.10% of first-tier predictions. Other one-sign rules use it every time. None has a paired 95% descriptive improvement interval excluding zero on either endpoint. For split versus default, the reduction in rejection is −0.14 percentage points (−0.69 to +0.40), and the change in top-tier fit is −0.60 (−2.24 to +1.19).

The planned wider count, across 952 prompts and 14,765 rows, gives 3.50% recorded flags without a reply and 3.54% with a sign split. Its many missing blocks dilute rates. Never interpret the complement as acceptance. No missing ranking was filled from an alternative survey question.

## 3 · Did the alternatives leave room to improve?

We privately chose a second candidate covering as many training raters missed by the default as possible. We then checked the held-out person. For the 279-prompt subset, the table shows where an infallible choice between these particular answers could matter.

| Which candidate meets the criterion? | No explicit flag | In personal top tier |
|---|---:|---:|
| Both | 61.78% | 4.86% |
| Default alone | 26.27% | 52.90% |
| Backup alone | 6.16% | 21.88% |
| Neither | 5.78% | 20.36% |

The backup alone was a top choice 21.88% of the time, compared with 14.92% for a uniformly random backup. This is room for improvement under perfect information. It also comes with a risk. If a signal had the same accuracy in both kinds of discordant cases, the break-even accuracy would be 52.90 / (52.90 + 21.88), or 70.74%. It would be 81.00% for avoiding flags. Neither number is a product threshold.

Even matching on *all* available same-prompt signs with a simple three-neighbor rule gave 57.94% top-tier fit. Using all signed magnitudes gave 57.15%. These checks do not rule out a better predictor. They provide little reason to burden a user with a full questionnaire.

## Interpretation and scope

A useful question should expose a decision the assistant can act on. There must also be a credible way to distinguish which outcome this person needs. The data cannot establish what a real person would disclose before seeing work. The ratings came after exposure to the candidates, the research prompts are synthetic and the recorded choices belong to evaluators. Knowing a sign is an idealization. This analysis neither measures the skill nor trains it on participant data.

[Initial plan](HUMAN-PLAN.md) · [Shuffle](SHUFFLE.md) · [Outcome plan](CHOICE.md) · [Schema correction](SCHEMA.md) · [Coverage diagnostic](BOUND.md) · [Reproduce](README.md)

OpenAI (2025). [CoVal: Public Input on Model Defaults, Version 2.0](https://huggingface.co/datasets/openai/coval/blob/eec757bc2949be0be096283dba32e0f3330cecef/README.md). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We derived aggregated statistics, selected shared rating panels and simulated decisions. No original texts, profiles or row identifiers are distributed. No endorsement is implied.
