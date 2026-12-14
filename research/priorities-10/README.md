# Unsaid Focus

**Which unspoken choice changes the work?** Study 10 asks whether an assistant can identify the missing decision before presenting examples or contacting the user.

[Read the report](report.pdf) · [Model results](RESULTS.md) · [Human data](HUMAN.md) · [Methods](METHODS.md) · [Research journal](LOG.md)

A museum requests a presentation. Trustees will take one vote after the talk. The missing decision may be the motion they need to approve. If the same deck runs unattended between talks, how long each visitor has to follow it may matter more. The job title alone cannot establish the difference.

## What we learned

- Naming the relevant work field as a separate task gave **197/256** matched context pairs with Focus, **195/256** with the 0.5 reference and **184/256** with the shared task alone. The evidence does not establish an incremental advantage over the reference.
- Judging the assistant's actual question was harder. An early reader test rewarded mere repetition on 91/128 controls. A stricter method eliminated those false positives and missed 31/128 direct target questions. The Focus advantage over the reference was uncertain.
- On 279 CoVal prompts with recorded assessments, learning one disputed criterion did not reliably improve held-out first-choice predictions. The participants never used Unsaid.

**Research only.** Production behavior is unchanged. No result measures how often real users accept work created with Focus.

## Try it

Copy the [unsaid-focus folder](unsaid-focus/SKILL.md) with its agent metadata into a supported skills directory and invoke `$unsaid-focus`. For a reversible rehearsal, ask for a plan for a board presentation and mention what happens after the presentation. Observe which decision is raised. The instruction supplies no storage or delivery channel.

The separate [planner instrument](detect.py) asks for a work field before deciding whether to send a message. The measurement applies to that invocation, not every session in which the skill is present. A candidate product flow would give the host this field, check existing evidence, and send an observation to the usual router only if necessary. Test the actual handoff and the result before rollout.

[Download the offline explorer](explore.html) and open the saved HTML locally. It has no dependencies, external requests or persistence. The two panels refer to separate studies.

## Reproduce locally

In this directory inside the study branch or lab archive, run Python 3.9+ on POSIX. The walkthrough uses an isolated fictional profile and ledger.

```sh
python3 -B test_study.py
python3 -B recount.py
python3 -B diagnostic.py
python3 -B planner.py
python3 -B demo.py --stage intake --threshold medium
python3 -B demo.py --stage execution --pending
python3 -B demo.py --stage delivery --threshold high
```

The [cases](tasks.json), [model prompts](design.py), [first pass](coded.csv), [echo control](echo.csv), [field codes](fields.csv) and [planning codes](detected.csv) support an offline recount. Rows contain local sequential item numbers to share grades. The numbers do not identify people. International characters are encoded in UTF-8. [File checksums](SHA256SUMS.txt) cover this study.

## Optional reproduction from the original public data

The numerical aggregates are included. Recomputing them requires network access to the two pinned [CoVal files](https://huggingface.co/datasets/openai/coval/tree/eec757bc2949be0be096283dba32e0f3330cecef). See the [source terms](https://huggingface.co/datasets/openai/coval/blob/eec757bc2949be0be096283dba32e0f3330cecef/README.md) first. The scripts read data into memory, check the expected hashes and print only summaries. No model account or access key is needed.

```sh
curl -q -fsSL https://huggingface.co/datasets/openai/coval/resolve/eec757bc2949be0be096283dba32e0f3330cecef/conversation_rubrics.jsonl | python3 -B ratings.py
curl -q -fsSL https://huggingface.co/datasets/openai/coval/resolve/eec757bc2949be0be096283dba32e0f3330cecef/conversation_rubrics.jsonl | python3 -B shuffle.py
python3 -B choice.py --fetch-public
python3 -B bound.py --fetch-public
```

The corresponding summaries are [ratings](ratings.json), [shuffle](shuffle.json), [choice](choice.json) and [coverage](bound.json). The [report source](report.tex) builds with pdfLaTeX. The public files exclude original participant rows, personal settings, private conversations and provider transcripts.
