# Research log and process graph

**13 December 2026 · Study 06 · Development only**

Provisional manuscript title *When the Brief Leaves Out the Decision — Discovering Acceptance Criteria with Minimal Interaction*. This notebook preserves the experiment record for a later paper. It is not a preprint submission or a product release.

## Change log

| Step | Intervention and evidence | Decision |
|---|---|---|
| 01 | Retained the measured 0.5 source and its historical outcomes. Reviewed preference elicitation, context updates and limited interaction. | Keep detection, advice, visible questions, delivery and user cost as different variables. |
| 02 | Gemini 4 Neon Medium suggested manipulating evidence within the same task and measuring costs separately. Gemini 4 Hydrogen Medium contributed candidate creative briefs. The coordinator reviewed the tasks and acceptance tests. | Freeze twelve new families and the comparison before collection. |
| 03 | Changed the wording of two synchronized instruction surfaces in a temporary copy, preserving the router. Skill length went from 358 to 346 whitespace words including metadata. | Compare 0, C and P using the same bare requests and matched context controls. |
| 04 | Observed direct answers while native trials were still running. Frozen exploratory amendment added a reversible draft plus one optional switch. | Keep this comparison separate. Count every option as attention and every alternate as work. |
| 05 | Gemini 4 Hydrogen Medium made masked selections on short labels. Two independent grading passes scored the drafts. Only three primary failures could be rescued by perfect choice. | Freeze a second amendment to vary how much relevant context reaches the generator. |
| 06 | Supplied zero, short and full signals with the same generation instruction. Preserved negative, unchanged and positive results. | Treat relevance as supplied by the experimenter. No automatic recovery claim. |
| 07 | Gemini 4 Neon Medium flagged the exact scripted answers as an optimistic assumption. Recounted the common direct-answer subset, language splits and actor sensitivity. | Retain the current baseline. No global preference, installer, stable release or delivery setting was changed. |

## Process graph

```mermaid
flowchart TD
    B[Freeze fictional tasks and two owner tests] --> H[Observe the bare request]
    B --> C[Change evidence within a family]
    H --> R[Observe submissions and advice]
    C --> R
    R --> Q{Relevant question}
    Q -->|Yes| F[Release one scripted reply]
    Q -->|No| D[Keep owner direction hidden]
    F --> G[Grade final artifacts and charge interruptions]
    D --> G
    G --> P[Explore a default and one optional switch]
    P --> L[Compare simulated selection with either draft]
    L --> K[Compare zero short and full cues]
    K --> A[Audit paired changes and reviewer disagreements]
    A --> S[Keep baseline and design a fresh user test]
```

## Research context

- [PrefEval](https://arxiv.org/abs/2502.09597) studies explicit and implicit preferences. We distinguish use of an approved example from discovery of a missing criterion.
- [Latent information discovery](https://arxiv.org/abs/2510.17132) motivates measuring the value of a dialogue by what the agent learns and uses. Here the unit of evaluation is a submitted artifact.
- [Implicit preference updates](https://arxiv.org/abs/2612.06323) motivates checking whether current evidence displaces an older precedent. Our override is explicit, so it is an easier test.
- [Clarification under limited interaction](https://arxiv.org/abs/2610.04719) motivates a limited question budget. This experiment keeps interruptions and outcomes separate and assumes no universal exchange rate.
- [Stated and revealed priorities](https://arxiv.org/abs/2612.01609) motivates caution about synthetic owner tests. A person can evaluate a real artifact differently from how they describe an ideal one.

These papers supplied design ideas. No external benchmark scores or items were imported. All reported counts concern our own constructed tasks.

## Next falsification

Use fresh tasks with creators who know their intended use. Record what they would accept privately before exposing them to an assistant. Include people who genuinely accept either direction. Randomly assign the current policy, a policy using a relevant existing example where authorized, and a single optional cue when the result would change. Give every arm the same access to evidence. Allow skipping, short replies, different answers, and no preference. Keep independent work moving. Hold required facts and permissions to their own rules.

Measure first artifact accepted without material editing, revision effort, observed interruption time, ignored options and extra generation. Test whether using context helps when no extra interaction is permitted. Report missed preferences and false alarms by family. Freeze the contrasts before running. Drop a more elaborate design if it offers no credible gain over the existing workflow on comparable work and user cost.
