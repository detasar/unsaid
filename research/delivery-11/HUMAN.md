# Can a person actually use it?

**No participant trial has been scored.** The headline numbers concern fictional needs and automatic file checks. A file that passes could still disappoint someone. This instrument supports a separate voluntary usability exercise.

## Run a blind exercise

Open the HTML file in [review.zip](review.zip) locally. It contains the samples and works without network access, accounts or credentials. To rebuild it instead, run `python3 -B review.py --build local-review.html` in this folder. Use a fresh filename.

1. Read the consent statement. Participation and export are optional. Choose English, Turkish or both for the orders. The controls and instructions are in English.
2. A session starts with eight randomly selected, distinct jobs. For each one, attempt the stated task using the delivered text or file in a suitable test environment. Use only fictional data. Treat files as untrusted. Do not run SQL against a live database or authorize real-world actions.
3. Record **Used unchanged** only after you put the exact file to use. **Required editing** means you changed it before use. You can record editing minutes. Choose **Could not use** for a failed attempt. **Read only** and **Not tested / skip** stay outside the attempted denominator. Some formats require external fixtures or applications that you may not have. Skip if appropriate.
4. Stop at any time, extend to more distinct jobs or export the coded results. Closing the tab loses responses that have not been exported. The page has no storage, uploads or analytics. Your browser may retain files you deliberately download.

The pool contains 64 jobs × 2 uses × 4 models × 2 policy conditions. Each session randomly selects one sample per chosen job. The procedure masks the model and condition from the interface. A technically knowledgeable reviewer with the repository could reconstruct assignments. Keep the answer key away from the review session.

## Interpret an export

The JSON or CSV contains only a coded sample ID, outcome, attempt status and optional editing minutes. Keep exports private. An authorized analyst can tally consented JSON exports locally.

```sh
python3 -B review.py --aggregate study11-review.json
```

The report keeps model and policy separate. A null rate means no attempted uses for that cell. Sample IDs encode no personal information but become linkable to the synthetic task through the codebook. Individual records and brief text do not belong in a public report. Skips, attempted counts and missing times matter. An export is not proof of distinct participants.

## Stronger next test

Recruit consenting people with work they actually intend to use. Before revealing a candidate, have the requester record the use and a check they can demonstrate. Assign one assistant condition per job, balance task type and model across conditions, and prevent repeated exposure to the same task. Record the number of questions, real use with zero edits, time spent revising and abandonment. Report attempted and assigned denominators separately. Do not transmit or retain the work itself without separate permission.

Decide the analysis, smallest worthwhile gain, participant-level clustering and sample size before collection. A volunteer reviewing fictional output provides different evidence from a recipient using a deliverable in everyday work.
