# Unsaid 06 · Which missing detail changes the work?

Two people ask for one opening slide. One will speak over it. The other will leave it in a silent exhibition. Asking which object to feature can produce a polished slide for the wrong use.

**The most useful signal was often very short.** In a controlled drafting experiment, three models met 18 of 72 fictional owner requirements without a cue, 50 with a short direction or example and 65 with a full reply. The experimenter supplied those cues. The unsolved part is finding the relevant distinction without making people specify everything.

[Read the findings](RESULTS.md) · [Inspect the methods](METHODS.md) · [Follow the research log](LOG.md)

| Experiment | What changed | Primary readout |
|---|---|---|
| Native policy | Same tasks with no policy, the 0.5 reference or a rewrite | 22, 36 and 32 of 72. Retain 0.5. |
| Optional second draft | Keep the first, select by short labels or assume perfect selection | 18, 28 and 31 of 72. The suitable draft was often missing. |
| Supplied context | No cue, a short signal or a complete direction | 18, 50 and 65 of 72. Creative tasks often needed more than the first hint. |

These are separate protocols with different generators and evidence. Each denominator comes from 12 fictional families × 3 actors × 2 owner tests. The samples overlap. Human satisfaction, time and fatigue remain unmeasured. An interruption, an extra draft and a word of visible text are distinct costs.

**Research only.** The proposed wording did not meet the criteria for further promotion. This directory adds no live behavior. It contains the record of Study 06, with no 0.6 release implied.

## Reproduce the counts

Run in this directory with Python 3.9 or later. No credentials, network, inference or third-party packages are needed. The first command checks the public file digests on macOS and on systems with shasum installed.

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 -B test_study.py
python3 -B recount.py
python3 -B contrasts.py
```

The last two commands emit JSON. [design.py](design.py) prints the 252 fictional first turns if run separately. The scripts recompute comparisons from coded observations. They do not regenerate model output. Keep the hidden tests out of future actor prompts and use fresh tasks for confirmation.

## Record map

| File | Contents |
|---|---|
| [Primary plan](PROTOCOL.md) · [freeze](FREEZE.sha256) | Original comparison and decision rule |
| [Preview plan](EXTENSION.md) · [freeze](PREVIEW.sha256) | Exploratory label selection and costs |
| [Cue plan](CUES.md) · [freeze](CUES.sha256) | Exploratory information intervention |
| [Families](families.json) · [cues](cues.json) | Synthetic English and Turkish test instruments |
| [Turns](turns.csv) | 252 native first turns, source of interruption and threshold counts |
| [Outcomes](outcomes.csv) | 384 native outcomes, including assigned controls |
| [Previews](previews.csv) | 156 owner rows representing 108 briefs and 216 scored artifacts or artifact-owner combinations |
| [Cue outcomes](cue-results.csv) | 216 owner tests on 180 artifacts |
| [Checks](checks.py) · [tests](test_study.py) | Mechanical subset and integrity checks |
| [Recount](recount.py) · [contrasts](contrasts.py) | Main counts, sensitivity and exploratory paired contrasts |

The research texts `candidate.md` and `preview.md` are evaluated interventions. Neither is an installation recommendation. The [methods](METHODS.md) describe arm, state, owner and reader codes.

- **Turns** use the first accepted basis and the presence and impact of submitted decisions. Low, medium and high are binary recommendations for fixed inputs. A successful submission need not contain an observation. Question and other are the primary and second classifications. Words counts all visible text when a decision is requested. Updates, update_words and final_words count progress messages and whitespace words separately.
- **Outcomes** use a and b for counterfactual owners and c for a single control. Primary and second are reader grades. Machine is Y, N or a dot for inapplicable checks.
- **Previews** repeat offer, validity, extra draft and combined label length for each owner. Count these once per actor, family and state. Choice is keep, switch, unclear, missing or none. A dot in an alternate grade means there was no alternate. Initial, alternate and selected success are calculated separately.
- **Cues** use Z, K and F for no cue, short cue and full direction. Z reuses the identical artifact across both owners. One request with two possible owners counts as two outcomes and one opportunity for interruption.
