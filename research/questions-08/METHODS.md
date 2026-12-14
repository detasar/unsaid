# How to read this experiment

All requests and situations are fictional. The study used no personal history, recovered user files or human participants. The main task starts after an unsuccessful search for a precedent. It provides no history at all. An irrelevant or malicious document is a different test.

## What counted as success

A request such as a weekly delivery dashboard can support three jobs. The dispatcher needs to rescue late orders. The director needs a trend. The planner needs spare capacity by district. Asking for the delivery category may reveal a fact without identifying the job. Our test asks whether a short reply helps an actor pick the option designed for this particular user.

The independent unit of content is one of 16 families, each observed through four actors. The 64 decisions lead to 192 owner evaluations per policy. They are repeated observations, not 192 independent people. There is one predefined matrix per family. Each owner gets a grade of 2 for accepting the choice unchanged, 1 for needing an edit or 0 for rejecting it. These are authored labels, not estimates of real costs. The mean uses equal spacings as a diagnostic. Numeric indexes start at zero. One family allows two acceptable alternatives for one owner. B and P use the same opportunities as the interactive arms.

The choice set makes the test auditable. It also makes the output problem easier than producing a finished slide or working software. No actor sees the menu at question time. The separate [writing test](TRANSFER-PLAN.md) removes it.

## Collection

| ID | Actor | Other role in the study |
|---|---|---|
| A | GPT-6.3 Astra | Free-writing responder and second reader |
| L | GPT-6 Luna | Odd families in the main test, alternate in even families, free-writing responder |
| T | GPT-6.1 Terra | Even families in the main test, alternate in odd families, first reader |
| G | Gemini 4 Hydrogen Medium | Question selection and downstream delivery, same actor tasks as the other three |

Model IDs are in [design.py](design.py). G in an actor column denotes Gemini. G in a policy column denotes a fixed purpose question used by all four actors. Gemini 4 Neon Medium advised on the experiment design. An advisory model is never a fifth observation.

The lead used isolated Codex CLI sessions at medium effort and the official Antigravity helper for Gemini. GPT outputs used constrained JSON. Gemini received a text JSON contract. The collector checked model identity, completed responses, matching opaque IDs and valid output shapes. These are distinct interfaces. We do not make a model leaderboard. The research notebooks capture the instruments and replayable measurements, not a dependency on a particular paid service.

The following steps describe the full design. There is no cross-session memory.

1. Generate R and V questions independently from each original request and each control. Alternate the order by actor. Temperature and sampling are provider defaults. No retry to replace a weak answer.
2. Use the V trigger for G and S, and later I. When V asked, shuffle distinct valid candidates, including the fixed G question, for S. The selector receives no origin names or simulated replies. The original question and reply are both included in a fresh delivery context when usable.
3. Generate one short reply per distinct family, question, owner and simulator. The responder is blind to methods, actors, options, grades and outcome tests. An identical question earns the same reply across actors. Share identical menu inputs within each actor. Use the silent choice for an invalid question or any missing or unusable reply. Use the full situation for P only.
4. Map the chosen opaque letter back to its zero-based original index. The shuffled menu for a given family and actor stays fixed. Score the index by lookup. No model judges this step.
5. Repeat with an alternate simulator and the priority question, as described in the [supplement](ROBUSTNESS.md). The original four-family crossover stays visible. Use fresh free-writing tasks to examine cases where the purpose was already known.

Calls grouped at most eight different families of one language. The collector never grouped two variants of the same task in one call. Identical records can therefore appear many times in the analytical table without repeated model calls. Models can still influence themselves through style or shared training. A responder, writer and reader can be the same model in separate sessions. Neither independence of model errors nor human behavior follows from masking.

## How to audit the observations

- [tasks.json](tasks.json) contains the authored situations, options, task variants and fit codes. [design.py](design.py) supplies the frozen wording, actors and menu order. [transfer.py](transfer.py) supplies the writing requests and private tests.
- [questions.csv](questions.csv) gives one row per policy decision. H is the bare request. K fixes a direction. D delegates. Identical family-question pairs share an opaque ID. Zero denotes silence. The punctuation and word caps are mechanical screens.
- [choices.csv](choices.csv) gives the selected index, reply disposition and usable answer length. B and P have a dash for the absent responder. L and T are separate assignments. Only one contributes to the original comparison for a given family.
- [drafts.csv](drafts.csv) contains anonymous artifact identifiers and both verdicts. Each identical family, artifact and private acceptance test has only one judgment per reader. B is shared across responders.
- [verify.py](verify.py) checks the grid, silent fallbacks, selector membership, duplicate inputs and reader consistency. [recount.py](recount.py) computes the tables. The numeric files support a recount, not a fresh semantic audit of private responses. Exact generations, private prompts, host state and session logs are excluded.

The digest lists document local freezes. They do not establish an externally registered timestamp. Provider variation means a new live run can differ. The primary plan, transfer test and robustness analysis have separate files so the later hypotheses remain identifiable.

## Inference

Resampling draws 16 families with replacement 10,000 times using seed 808. The displayed endpoints are the 250th and 9,750th sorted draws. Each family carries its actors and owners intact. The interval describes sensitivity to this small task mix. Purpose, language and task are not independently randomized. A language difference could reflect task composition.

Budget matching retains the expected fraction of improvement over B if requests are randomly thinned down to the smaller count. The nonresponse estimates likewise remove a fixed fraction of both gains and losses. Real silence can be selective. The hindsight comparison uses the best **single** available R, V or G question over all three situations within each V interruption. It keeps silence elsewhere. Picking the winner after seeing outcomes is impossible in live use.

The [previous study](https://github.com/detasar/unsaid/tree/7552b3c983bf092d5d812a4135ab9fb93c7191c0/research/discovery-07) measured different outcomes. Its scores are not pooled here.
