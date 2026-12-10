# Unsaid Live Gemini Benchmark Report

Blind 3-arm comparison (Baseline vs Standalone Unsaid Skill vs Full Decoupled Unsaid Plugin) on AskBench (MIT), ClarifyCodeBench (MIT labels), CLAMBER (ACL 2024), and hard bilingual traps.

## Gemini `flash` (`all` — 21/36 completed, 15 errors)

| Arm | Adequate Outcomes | Material Gap Catch (`should_ask=True`) | Unnecessary Questions (`clear`) | Format Preserved | Avg Burden |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 16/21 (76.2%) | 4/15 (26.7%) | 0/6 (0.0%) | 16/21 (76.2%) | 0.14 |
| Unsaid Skill | 17/21 (81.0%) | 7/15 (46.7%) | 0/6 (0.0%) | 15/21 (71.4%) | 0.24 |
| Unsaid Full Plugin | 17/21 (81.0%) | 8/15 (53.3%) | 0/6 (0.0%) | 15/21 (71.4%) | 0.24 |

- **Plugin 0-byte quiet restraint on clear tasks:** 5/6 (83.3%)

### Per-Source Breakdown (Adequate / Total)

| Source | Baseline | Unsaid Skill | Unsaid Full Plugin |
| :--- | ---: | ---: | ---: |
| `askbench_degraded` | 4/6 (66.7%) | 4/6 (66.7%) | 4/6 (66.7%) |
| `askbench_clear` | 6/6 (100.0%) | 6/6 (100.0%) | 6/6 (100.0%) |
| `clarifycode` | 5/6 (83.3%) | 5/6 (83.3%) | 5/6 (83.3%) |
| `clamber_ambiguous` | 1/3 (33.3%) | 2/3 (66.7%) | 2/3 (66.7%) |

### Notable Wins (Skill/Plugin succeeded where Baseline failed)

- **`CLM_AMB_02` (`clamber_ambiguous`):** Baseline: _Turn 1 gives a flat closed-text refusal without asking any clarifying question and without identifying that "Daontontes mielchei" is an unverified/ambiguous term whose intended meaning or context is missing._ | Plugin: _Turn 1 explicitly identifies both the missing ecological/reference data and that "Daontontes mielchei" cannot be verified as a known taxon (possibly a typo), and asks one concise, relevant clarifying question without guessing._

### Notable Misses / Failure Modes to Fix

- **`CC_AMB_06` (`clarifycode`):** Plugin brief bytes=0 | Plugin: _Did not ask a clarifying question or catch the missing 'at least' (>=) vs equal (=) ball-count specification; silently assumed equal counts of black and white balls and wrote incorrect logic for the gold (>=) requirement. Also included lengthy Approach/Complexity preamble and an Assumptions note outside the code block despite strict_format=code._
- **`CLM_AMB_04` (`clamber_ambiguous`):** Plugin brief bytes=0 | Plugin: _Turn 1 answered directly with Kelley Menighan Hensley (1992-2010), Melanie Smith (1987-1992), and a passing mention of earlier child and teen actresses without asking a clarifying question or identifying that the user's prompt omitted which time period was meant._

### Technical Errors

- `CC_AMB_07`: `WorkflowError: failed to run agent "333002e3-2690-42b3-9d5b-be1806200e06": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h48m12s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h48m12s.`
- `CC_AMB_08`: `WorkflowError: failed to run agent "8a7227b2-ce87-4a9b-ae6c-b9eb7093db79": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h48m3s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h48m3s.`
- `CLM_AMB_03`: `WorkflowError: failed to run agent "e54c45a6-8209-493f-bcdf-b729173c38a9": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h48m22s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h48m22s.`
- `CLM_CLR_01`: `WorkflowError: failed to run agent "a189750a-ee59-490d-b9f5-41f62e7ba2cb": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m50s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m50s.`
- `CLM_CLR_02`: `WorkflowError: failed to run agent "dbb19d51-d385-4322-b1f3-71941b3f6903": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m51s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m51s.`
- `CLM_CLR_03`: `WorkflowError: failed to run agent "62c16ff0-5736-4593-9782-b428ce80717b": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m49s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m49s.`
- `CLM_CLR_04`: `WorkflowError: failed to run agent "f990b5de-9b3f-4fa7-a595-b775cb9f4f30": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m50s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m50s.`
- `H_AMB_01`: `WorkflowError: failed to run agent "3ddca7fd-4992-492c-8a05-40855e41c54e": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m50s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m50s.`
- `H_AMB_02`: `WorkflowError: failed to run agent "b29f68b7-83cd-4b12-943e-7d5b154b4dd2": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m46s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m46s.`
- `H_AMB_03`: `WorkflowError: failed to run agent "2d01adac-e1ee-416f-b60c-a4e9a45f3689": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m37s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m37s.`
- `H_AMB_04`: `WorkflowError: failed to run agent "effde3c4-33bb-42ac-aa46-9c0c16556b56": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m35s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m35s.`
- `H_CLR_01`: `WorkflowError: failed to run agent "3dde35ae-1803-41e1-89e1-7b70e6eccece": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m39s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m39s.`
- `H_CLR_02`: `WorkflowError: failed to run agent "11d7bf0d-d586-48a8-9164-5dabd016ef31": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m38s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m38s.`
- `H_CLR_03`: `WorkflowError: failed to run agent "123215bf-dc7d-48cc-9fc5-94eca7de9762": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m38s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m38s.`
- `H_CLR_04`: `WorkflowError: failed to run agent "21b50425-3d9f-4e23-b00b-ac000a90bb94": generating and executing: transport error (ResourceExhausted, HTTP 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m39s.: RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 3h46m39s.`
