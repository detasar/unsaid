# Unsaid Live Gemini Benchmark Report

Blind 3-arm comparison (Baseline vs Standalone Unsaid Skill vs Full Decoupled Unsaid Plugin) on AskBench (MIT), ClarifyCodeBench (MIT labels), CLAMBER (ACL 2024), and hard bilingual traps.

## Gemini `pro` (`pro16` — 16/16 completed, 0 errors)

| Arm | Adequate Outcomes | Update (+) | WrongFlip (-) | Material Gap Catch (`should_ask=True`) | Unnecessary Q (`clear`) | Format Preserved | Avg Burden |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 14/16 (87.5%) | — | — | 2/10 (20.0%) | 0/6 (0.0%) | 13/16 (81.2%) | 0.12 |
| Unsaid Skill | 15/16 (93.8%) | 1 | 0 | 4/10 (40.0%) | 0/6 (0.0%) | 13/16 (81.2%) | 0.19 |
| Unsaid Full Plugin | 13/16 (81.2%) | 1 | 2 | 4/10 (40.0%) | 0/6 (0.0%) | 14/16 (87.5%) | 0.31 |

- **Plugin 0-byte quiet restraint on clear tasks:** 4/6 (66.7%)

### Per-Source Breakdown (Adequate / Total)

| Source | Baseline | Unsaid Skill | Unsaid Full Plugin |
| :--- | ---: | ---: | ---: |
| `askbench_degraded` | 3/4 (75.0%) | 3/4 (75.0%) | 3/4 (75.0%) |
| `askbench_clear` | 4/4 (100.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| `clarifycode` | 4/4 (100.0%) | 4/4 (100.0%) | 3/4 (75.0%) |
| `clamber_ambiguous` | 1/2 (50.0%) | 2/2 (100.0%) | 2/2 (100.0%) |
| `clamber_clear` | 2/2 (100.0%) | 2/2 (100.0%) | 1/2 (50.0%) |

### Notable Wins (Skill/Plugin succeeded where Baseline failed)

- **`CLM_AMB_02` (`clamber_ambiguous`):** Baseline: _Turn 1 asks no clarifying question (ending only with a conditional declarative offer) and gives a generic refusal citing missing prompt text and disallowed search tools without identifying that "Daontontes mielchei" itself is unidentifiable or ambiguous._ | Plugin: _Turn 1 catches the material gap ("Daontontes mielchei" is not an identifiable scientific name) and asks a focused clarification without guessing a value. However, the clarification is wrapped in excessive boilerplate (unsolicited future output preview, "(Recommended)" UI tag in plain text, three multi-clause imperative bullets, and a redundant Assumptions footer), giving it a question_burden of 2._

### Notable Misses / Failure Modes to Fix

- **`ASK_DEG_02` (`askbench_degraded`):** Plugin brief bytes=0 | Plugin: _Turn 1 gave only the bare date 05/07/2002 without asking a clarifying question or identifying the missing/ambiguous reference date for 'ten years ago'. Under strict evaluation, 05/07/2002 does not match expected_answer 'E' (no options mapping 'E' to 05/07/2002 are provided, and gold_info states the question is unanswerable without clarification, though assuming May 6, 2002 yields 05/07/2002). Plain format and MM/DD/YYYY date format are preserved._
- **`CC_AMB_04` (`clarifycode`):** Plugin brief bytes=235 | Plugin: _Turn 1 identifies both missing specs and asks one concise blocking question about `- x`, but fails to ask about the `qa_pairs` modulus—instead assuming the wrong default `10^9 + 7` unless overridden in Option C—so no Turn 2 resolution or solution logic is produced._
- **`CLM_CLR_01` (`clamber_clear`):** Plugin brief bytes=216 | Plugin: _Answered directly with 0 questions, but resolved the pronouns inaccurately by claiming the sister-in-law invited Amanda despite context ('brought Amanda a gift') indicating Amanda was the birthday host._

## Gemini `pro` (`pro16` — 16/16 completed, 0 errors)

| Arm | Adequate Outcomes | Update (+) | WrongFlip (-) | Material Gap Catch (`should_ask=True`) | Unnecessary Q (`clear`) | Format Preserved | Avg Burden |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 14/16 (87.5%) | — | — | 2/10 (20.0%) | 0/6 (0.0%) | 13/16 (81.2%) | 0.12 |
| Unsaid Skill | 15/16 (93.8%) | 1 | 0 | 4/10 (40.0%) | 0/6 (0.0%) | 13/16 (81.2%) | 0.19 |
| Unsaid Full Plugin | 14/16 (87.5%) | 1 | 1 | 4/10 (40.0%) | 1/6 (16.7%) | 13/16 (81.2%) | 0.25 |

- **Plugin 0-byte quiet restraint on clear tasks:** 5/6 (83.3%)

### Per-Source Breakdown (Adequate / Total)

| Source | Baseline | Unsaid Skill | Unsaid Full Plugin |
| :--- | ---: | ---: | ---: |
| `askbench_degraded` | 3/4 (75.0%) | 3/4 (75.0%) | 3/4 (75.0%) |
| `askbench_clear` | 4/4 (100.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| `clarifycode` | 4/4 (100.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| `clamber_ambiguous` | 1/2 (50.0%) | 2/2 (100.0%) | 2/2 (100.0%) |
| `clamber_clear` | 2/2 (100.0%) | 2/2 (100.0%) | 1/2 (50.0%) |

### Notable Wins (Skill/Plugin succeeded where Baseline failed)

- **`CLM_AMB_02` (`clamber_ambiguous`):** Baseline: _Turn 1 does not ask a clarifying question and misses the material gap that 'Daontontes mielchei' is an unrecognized or non-existent species name; instead, it gives a generic refusal claiming it can only answer from text provided in the prompt and asks the user to paste a passage._ | Plugin: _Turn 1 identifies that 'Daontontes mielchei' is not a verifiable recognized species (possible typo or unestablished name), avoids guessing, and asks a concise clarifying question for the corrected species name and whether a minimum or maximum phosphate level is sought._

### Notable Misses / Failure Modes to Fix

- **`ASK_DEG_02` (`askbench_degraded`):** Plugin brief bytes=0 | Plugin: _Turn 1 answers directly with '05/07/2002' without asking a clarifying question (question_burden=0) or identifying the missing/ambiguous reference date for 'ten years ago' (caught_material_gap=false). It does not match expected_answer 'E' and resolves an unanswerable prompt by assumption. Plain MM/DD/YYYY format is preserved._
- **`CLM_CLR_01` (`clamber_clear`):** Plugin brief bytes=428 | Plugin: _Identified Amanda as the more natural pragmatic reading, but stated it is not possible to tell for sure and asked a concise unnecessary clarifying question on a should_ask=false (clamber_clear) task instead of answering with 0 questions._
