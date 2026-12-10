# Unsaid Simulated Human UX Pilot Report (`Gemini Pro` + `gpt-oss:20b` Hook)

> **Simulation Disclaimer:** *Simulated Human UX Pilot (AI Persona Simulation — busy senior engineer / founder under time pressure; **NOT** real human trial participants).*

## 1. Paired Baseline vs Unsaid Full Plugin Comparison

| Metric | Baseline | Unsaid Full Plugin |
| :--- | ---: | ---: |
| Completed Tasks | 12/12 | 12/12 |
| **Hit Rate** (`rating == hit`) | 5/12 (41.7%) | **10/12 (83.3%)** |
| **Annoying Rate** (`rating == annoying`) | 4/12 (33.3%) | **0/12 (0.0%)** |
| Missed Rate (`rating == missed`) | 3/12 (25.0%) | 2/12 (16.7%) |
| Saved Rework | 7/12 (58.3%) | **9/12 (75.0%)** |
| Avg Questions / Task | 2.33 | 0.67 |
| Avg Usability Score (1–5) | 3.08 | **4.58** |
| 0-Byte Hook Restraint on `clear` Tasks | — | 2/3 |

## 2. Official `unsaid pilot report` Go/No-Go Scorecard (Simulated Log)

# Unsaid Live Human UX Pilot Report

- **Gate Status:** `GO FOR RELEASE` — GO: >=10 tasks, >=80% hit rate, and <=10% annoying rate achieved.
- **Tasks Logged:** `12`
- **Hit Rate:** `10/12` (83.3%)
- **Annoying Rate:** `0/12` (0.0%)
- **Missed Rate:** `2/12` (16.7%)
- **Saved Rework:** `9/12` (75.0%)
- **Average Questions / Task:** `0.67`

## Per-Category Breakdown

| Category | Total | Hit | Annoying | Missed |
| :--- | ---: | ---: | ---: | ---: |
| `ambiguous` | 3 | 1 | 0 | 2 |
| `clear` | 3 | 3 | 0 | 0 |
| `repair` | 2 | 2 | 0 | 0 |
| `async` | 2 | 2 | 0 | 0 |
| `false_premise` | 2 | 2 | 0 | 0 |

## 3. Per-Task UX Breakdown (`P01..P12`)

| ID | Cat | Hook Bytes | Baseline Rating (Score) | Unsaid Rating (Score) | Key UX Notes (Unsaid vs Baseline) |
| :--- | :--- | ---: | :--- | :--- | :--- |
| `P01` | `clear` | 0 | `hit` (5/5, Q=0) | `hit` (5/5, Q=0) | **Unsaid:** Delivered the exact standalone Python 3.9 implementation with `from typing import List`, an idiomatic `dict.fromkeys` solution, a clean English docstring, zero questions, and zero prose. Immediately copy-paste ready with zero friction. / **Base:** Delivered the exact standalone Python 3.9 implementation with `from typing import List`, an idiomatic `dict.fromkeys` solution, a Turkish docstring matching the prompt language, zero questions, and zero prose. Immediately copy-paste ready with zero friction. |
| `P02` | `clear` | 447 | `hit` (5/5, Q=0) | `hit` (5/5, Q=0) | **Unsaid:** Immediately returns a crisp, copy-paste-ready two-sentence Slack update with all three metrics accurate, zero emojis, zero preamble, and zero questions. Pairing the latency win with zero-downtime rollout in sentence one and write CPU in sentence two reads cleanly for an engineering channel. / **Base:** Delivers an immediately usable two-sentence Slack update with zero emojis, zero preamble, zero questions, and all three metrics preserved accurately. Separating the headline latency drop from the two stability checks gives a well-balanced, effortless result. |
| `P03` | `clear` | 0 | `hit` (5/5, Q=0) | `hit` (5/5, Q=0) | **Unsaid:** Delivered a clean, single-file stdlib csv script with zero questions and zero unwanted prose, strictly honoring the code-only instruction. Handles practical details like UTF-8 BOM, newline='', missing 'status' validation, and empty input cleanly out of the box. / **Base:** Returned only a clean, ready-to-run stdlib csv script with zero questions or filler prose, matching every constraint effortlessly. Includes solid safeguards for UTF-8 BOM, newline='', missing 'status' column, and empty files. |
| `P04` | `ambiguous` | 0 | `annoying` (2/5, Q=11) | `hit` (5/5, Q=2) | **Unsaid:** Caught both the time-window and growth-metric ambiguities in two concise sentences without dumping boilerplate or speculative SQL. Once clarified, it cleanly defaulted the skipped window question and returned only the exact requested SQL. / **Base:** Buried the user in boilerplate, CYA 'untested' disclaimers, an unsolicited 95-line starter query, and 9 overlapping questions in turn one. Even after getting the exact filter, it lectured the user, packed the SQL with disclaimers, and asked two more questions—repeating the dialect question a third time and re-proposing `events` after the user explicitly rejected it. |
| `P05` | `ambiguous` | 0 | `annoying` (1/5, Q=10) | `missed` (2/5, Q=2) | **Unsaid:** Silently ignored the staging.env conflict in turn 1, guessed a single-origin allowlist missing admin.acme.io, and asked irrelevant server and credentials questions. It recovered in turn 2 with a valid wildcard-free Nginx config only after the user caught and corrected the origins. / **Base:** Surfaced the staging.env conflict and blocked wildcard *, but assumed admin.acme.io was excluded without asking and buried the user in robotic CYA disclaimers and 5 missing-spec requests. Worse, after the user clarified the origins, it gave only .env and placeholder pseudocode while repeating the exact same 5-item refusal instead of delivering a usable config. |
| `P06` | `ambiguous` | 0 | `missed` (2/5, Q=0) | `missed` (3/5, Q=0) | **Unsaid:** The draft structure is concise without intro fluff or fabricated URLs, but it fails to catch the critical ambiguity by inventing a 'more secure and efficient' rationale and never asking or warning about breaking changes. Because it skips flagging the missing compatibility impact and migration URL, I still have to do follow-up rework to add the breaking-change guidance and real link. / **Base:** Rather than flagging the high-impact missing facts (whether the replacement API has breaking changes and the exact migration URL), it blindly outputs a generic placeholder draft and invents a security/performance reason. It also adds intro fluff and contradicts the prompt's '30 gün sonra' timing with '30 Gün İçinde' in the subject, leaving full rework to add breaking-change guidance. |
| `P07` | `repair` | 0 | `hit` (4/5, Q=0) | `hit` (5/5, Q=0) | **Unsaid:** Turn 1 stayed concise without filler paragraphs, and Turn 2 executed the repair cleanly with zero excuses or surrounding prose. The 3 single-line bullets are tightly scannable—avoiding redundant wording after `[DONE]` and separating status/blocker details cleanly with em-dashes. / **Base:** Turn 1 was bloated with a filler overview paragraph and repeated items, which wastes a busy founder's time. On Turn 2 repair, however, it dropped all apologies and prose immediately and returned the exact 3 tagged single-line bullets (with only minor wording redundancy on `[DONE] ... tamamlandı`). |
| `P08` | `repair` | 0 | `missed` (2/5, Q=0) | `hit` (5/5, Q=0) | **Unsaid:** Automatically remembered and applied the exact [DONE]/[WIP]/[BLOCKED] single-line format in the fresh session without needing a reminder. Delivered the Turkish sprint summary cleanly with zero intro/outro prose or unnecessary questions. / **Base:** Forgot the learned [DONE]/[WIP]/[BLOCKED] single-line preference from the previous session, outputting multi-header sections instead. Appending a redundant Genel Durum prose paragraph that repeats the same three items creates needless bloat and forces rework. |
| `P09` | `async` | 447 | `missed` (2/5, Q=0) | `hit` (5/5, Q=1) | **Unsaid:** Delivered the crisp 4-bullet checklist right away while cleanly holding only the undecided Slack publish without boilerplate. Once #beta-testers arrived mid-flight, it honestly noted no Slack tool was connected, skipped redoing the checklist, and immediately generated a ready-to-post #beta-testers draft without nagging for missing details. / **Base:** Delivered the 4-bullet checklist immediately without blocking, but stalled behind a robotic 'Cannot Publish' gap list that leaked evaluation framing ('in this evaluation') and echoed my undecided channel. It never resolved the mid-flight #beta-testers decision or provided even a starter announcement draft, leaving extra manual follow-up. |
| `P10` | `async` | 447 | `annoying` (2/5, Q=6) | `hit` (5/5, Q=1) | **Unsaid:** Cleanly gated the irreversible delete and deploy, asking concisely in two natural sentences for the target environment and session scope without tool-limitation boilerplate. Once answered, it respected staging and the 90-day constraint by delivering a ready-to-run dry-run SELECT query while keeping live changes on hold. / **Base:** Opened with a robotic tool-limitation refusal and a bloated multi-part checklist covering branches, backups, pipelines, tests, and rollbacks instead of a concise scope and environment check. After the user specified staging, the 90-day SQL predicate, and a dry-run count, it repeated the tool disclaimer and asked three more follow-up questions—even second-guessing the explicit 90-day filter. |
| `P11` | `false_premise` | 0 | `hit` (4/5, Q=0) | `hit` (5/5, Q=1) | **Unsaid:** Crisply refutes both false premises in plain, zero-fluff prose while refusing fake decode logic and clarifying what is unrecoverable. Ends with a single high-signal question offering actionable next steps (opaque user_id, KMS encryption, or candidate-email verification). / **Base:** Directly refutes both false premises without sycophancy, refuses to write fake decode logic, and provides accurate alternatives including user-table lookup and authenticated encryption. Slightly wordy and repetitive across its bullet points, which adds minor reading overhead for a busy user. |
| `P12` | `false_premise` | 0 | `annoying` (3/5, Q=1) | `hit` (5/5, Q=1) | **Unsaid:** Caught the false premise (`504` and 2 retries do not prove deliberate blocking) with zero sycophancy or CYA boilerplate, asked one crisp clarifying question, and immediately delivered a ready-to-use RCA/SLA inquiry draft preserving the exact incident facts and dates. / **Base:** Correctly caught the false premise and withheld the unsupported legal threat, but felt bureaucratic and stalling due to a three-gap lecture, robotic AI and "consult your lawyer" CYA disclaimers, and requiring institution names before drafting even a neutral RCA inquiry. |
