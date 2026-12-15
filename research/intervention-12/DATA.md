# Data dictionary and analysis guide

## Reproduce the record

Use a fresh copy of this directory and Python 3.9 or later. These commands only read public, fictional input. They have no network operations or third-party dependencies.

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 -B test_study.py
python3 -B recount.py | cmp - summary.json
python3 -B sensitivity.py | cmp - sensitivity.json
python3 -B evaluate_mechanism.py | cmp - mechanism-results.json
python3 -B explorer.py | cmp - explore.html
```

The tests cover input hashes, complementary panels, rendering of the actor and reader views, tie handling, incomplete panel exclusion, the deliberately forced alarm, measurement cuts, strict consumers, and paired recipient weights. The observation and scoring files suffice for local reanalysis. Repeating live inference would require access to the actors and readers. Providers can change behavior, so claims are limited to this collection.

## Primary tables

- [observations.csv](observations.csv) stores one row per valid panel member. `step` identifies the measurement in [Methods](METHODS.md). `model` and `arm` index actor and policy. `panel` starts at zero. Each main `key` has a domain letter, instance digit and `u` for unresolved or `s` for settled. The all-settled check is N panel 8. The extra paired tasks use suffixes p and q with variable meanings. Compute whether the outcome changes using [effect.py](effect.py).
- `value` is the probability estimate for D, priority for R, X, P or W, binary contact decision for N or V, and an unused zero for the question-only Q. A Q value is never a priority. On drafted questions `chars` counts Unicode characters after trimming outer whitespace and `words` counts whitespace-separated tokens. These are workload proxies.
- On unresolved jobs `votes` contains two digits, Luna then Terra. Read it as a string to preserve leading zeroes. A question mark denotes an unavailable grade. The short `digest` supports duplicate checks within the order. The model-generated drafts themselves stay private. The criterion requires two positive grades for a direct client and two twos for a recognition client. For a settled order the votes and digest are blank.
- [outputs.json](outputs.json) contains exact decoded synthetic file strings by actor and key. Suffix s means settled, u means no decision received, n and v mean the first and second reply respectively. [orders.py](orders.py) defines the two acceptable outcomes in the same order and checks each file. Do not execute supplied text as code.
- [probes.csv](probes.csv) associates the 108 [reader calibration examples](probes.py) with target and observed votes. [sessions.csv](sessions.csv) contains only stage, actor, arm, panel or reader batch, completion status and elapsed seconds for completed calls. The neutral executor uses arm B. Reader J has no arm. Time includes service variability and overlapping calls, so do not sum it to infer wall time. Setup, connectivity checks and design review are outside the experimental count.
- [mechanism.json](mechanism.json) stores the extra U decisions and K and L conditional outputs. Keys join step, model, policy and two-digit panel. [mechanism-results.json](mechanism-results.json) scores the comparison on common panels. This is a restricted method check.

## Reading the aggregates

[summary.json](summary.json) groups outcomes first by step, then by the concatenation of model and policy. For example, under N, LS is a Luna decision using the distributed skill. A hit is a needed contact and an extra is an unnecessary contact. A quiet case is correctly left alone. The detection cutoff also uses those names for predicted open and settled classes. A paired success requires contacting only the open side. In a capacity-limited arm many pairs cannot be covered. The strict, relaxed and optional results have their own panel lists. Read those lists before comparing counts.

For R and X the tie rule and cut size are identical across arms. The selection ceiling `cap` is per model. Z combines P priorities with Q messages. H ranks D estimates using the same tie rule and Q drafts. It is a post hoc sensitivity analysis. RX and RP show how many jobs remain selected on common panels. Multiplying `passed` by two gives integer half-units. Eligibility does not guarantee the output is correct.

[sensitivity.json](sensitivity.json) includes style, evidence, language and domain breakdowns, contact switches, separate file tests, the all-settled control and voluntary results with each domain left out. Shortest and longest controls use visible text length. A fixed-domain control chooses the same four domains in every panel. The random expectation averages all 495 such choices. None uses hidden answers to set the priority. These diagnostics were added after observing early scores.

## File provenance

- [Original plan](PLAN.md) and [input hashes](FREEZE.sha256)
- [Priority-only and consequential-change plans](SUPPLEMENT.md) and [hashes](SUPPLEMENT.sha256)
- [Separate drafting plan](SEPARATION.md) and [hashes](SEPARATION.sha256)
- [Conditional execution plan](MECHANISM.md) and [hashes](MECHANISM.sha256)
- [Study log](LOG.md), [paper source](report.tex) and [complete distribution hashes](SHA256SUMS.txt)

The hashes identify the exact local study inputs. There is no independent registration or external timestamp certification. No participant records, provider conversation logs or personal settings are required.
