# Study 11 · Locked comparison

15 December 2026 · No-edit use of delivered files

## Claim under test

Does adding the distributed Unsaid 0.2.0 instruction to a working assistant raise the chance that a file meets the recipient’s need **as delivered**? The primary endpoint is downstream task success under a specified fictional need. A person’s own report of using the result unchanged requires a separate, consent-based observation. This experiment cannot provide that observation on anyone’s behalf.

## Design

- Pair the same 64 new jobs across GPT-6.3 Astra, GPT-6 Luna, GPT-6.1 Terra and Gemini 4 Hydrogen Medium. Eight families each have four English and four Turkish orders. Treat each family as a dependence cluster. These are small, constrained files. No open-ended deck, design or prose quality claim follows.
- Each order admits two incompatible uses. In the main run, the two clients are indistinguishable before contact. Branch the same first response into two equally weighted outcomes. Never expose the answers, the other client or a menu of decisions to the actor. This balancing removes the reward for guessing the most common use. It overrepresents ambiguous tasks and imposes an artificial 50% ceiling on perfect execution without information. Report contact separately.
- B uses only the common host. S adds the distributed 0.2.0 skill. F adds the Study 10 Focus candidate. P adds general work-quality guidance of similar length to S. P controls for extra care and approximate length, imperfectly. Compare S minus B first. F and P are secondary. These are text interventions, without MCP, notifications, persisted profiles or a runtime detector.
- Two stages are mandatory in every arm. One optional question, then file delivery with the visible history in a fresh session. A common host explicitly permits contact, which can mask spontaneous differences. Independent shuffled batches have at most one job per family and language at each step and no twins. Match batches and pseudorandom record identifiers across arms within an actor. Rotate policy order across actors. Use deterministic instruments in design.py. Do not regenerate bad model answers.
- Deduplicate identical questions only within a job. Luna and Terra independently assess whether both client replies would directly answer one focused question, blind to actor and arm. Reverse reply order. Require two yes votes. Otherwise the client supplies no additional information. Reuse the identical file for both clients when information is identical. A matched question receives the actual need for each client in separate calls. Calibrate readers on direct choices and generic requests before interpreting effects. Report disagreements and worst-case sensitivity to credit for contested questions. The readers are also actors.
- A parallel control supplies a balanced client note in advance on 32 jobs (even within-family IDs). Measure unnecessary contacts and unchanged use. Contrast against those same job–side pairs in the main run. On 16 jobs (IDs 1 and 5 per family), collect two additional independent runs of S and B to examine stability. Keep repetitions separate.
- Test exact decoded file bytes as UTF-8 strings. Only consumer-native parsing is allowed. No removing wrappers or fixing data. Validate reference files, swapped needs and broken controls before running. For SQL, use read-only in-memory SQLite test data. For tables, JSON, subtitle, playlist and fixed-copy contracts, compare the parsed contents to the relevant reference. Inspect rejections separately from wrong-use files and other content errors. A technical pass may still be unacceptable to a person.

## Analysis and decision

Unit of primary analysis is a job, averaging two clients and then four fixed actors. Report numerator and denominator by actor and arm, paired improvements and losses, percentage-point differences, 95% descriptive ranges from 10,000 paired family resamples (seed 11011), and leave-one-family-out range. Assess each actor individually. Report how much of each loss accompanies silence, an unproductive question or a failed delivery after a useful reply. These are observable paths, not a causal decomposition of hidden reasoning. Compare the explicit-note control and P. Report question counts and words. No inference about annoyance.

Record provider failures separately. No fallback model or automatic retries. If a collection fails, preserve the missing cells and report paired coverage. No promotion solely on an automated win. Require a positive lower endpoint against B and no increase in already-settled interruptions before recommending expansion. Any recommendation for default use additionally requires direct evidence of human acceptance.

## Privacy and provenance

Only fictional work orders and minimal public policy text are sent to models. Keep raw runs, unfiltered conversations, account information and local configuration private. The offline review instrument is separate. Share only synthetic files that pass inspection. No contact with recipients or external actions. This dated local protocol is a prospective record, not third-party registration.
