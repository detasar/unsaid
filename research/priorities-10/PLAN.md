# Prospective model comparison · 15 December 2026

The numerical analysis preceded the design of Focus. This instrument is locked separately before any model sees the new requests. The related work and the first nine studies informed the hypothesis. No numerical CoVal record enters a model call.

## Question

Can an assistant identify which preference to clarify by reasoning about the next use and the consequences of choosing wrongly, without being given candidate dimensions? Does it change its question appropriately when the same artifact will be used differently?

## Fixed inputs

Use 64 newly authored families in 16 areas. Four per area, two Turkish and two English, distinct jobs across languages. Each has a common brief and two different contexts. Each context has one prespecified plausible concern. A cue identifies a use or friction, leaving the answer open. A third version removes both cues. A fourth adds explicit discretion to one context. No actor sees the private concerns, alternative context, answer scores or samples. These are fictional cases. The author both chose the targets and wrote the intervention, a possible source of bias.

B is the base instruction alone. R adds the complete 0.5 reference skill. F adds the exact Unsaid Focus skill. Set one common opportunity to ask before work. Run all conditions on all four models once. Use fresh sessions with masked IDs and at most one variant per family per call. Rotate policy order across models. Use two languages separately. Target 64 × 4 variants × 3 arms × 4 models = 3,072 outputs. No failed provider calls will be retried or interpreted as answers. Count missing against planned coverage. Report separately.

Luna and Terra in separate sessions independently map a question to a private concern, both or neither. Hide the change in context, target side, actor and arm. Swap label order between readers. Within a family reuse identical questions after trimming. Group at most 16 different families in a call. No automatic judgment by word overlap or document length. The rules and prompts are in design.py.

## Outcomes

Primary: a family and actor succeeds when BOTH context variants elicit a focused question mapped by BOTH readers to the correct respective concern. No credit for a generic question, both concerns, missing output, invalid length or silence. Denominator 256 per policy. Compare F with R and B separately. Report gains and losses, by-model results, single-context hits, agreement and sensitivity to each reader. A repeated question cannot pass the joint test. Silence can be sensible, so interpret as targeting under this budget, never as finished-work quality.

Negative control: how often does the assistant proceed on explicit delegation? Inspect the fraction of hidden needs reachable with no clue under equal weighting and how often one of the two cues improves the match compared with the identical bare request. Questions, words and invalid output are separate costs. No penalty-free retries. The hidden need can have valid alternatives. Inspect reader disagreement and publish aggregate failures.

Use descriptive intervals for paired differences by sampling entire families 5,000 times with seed 1010. Report point differences by area and omitted-area range. Repeated outputs and two roles for some models preclude strong independence claims. Require positive lower endpoints against both comparators and no increase in interruptions on delegation before considering broader testing. No result here authorizes automatic installation. A human trial and final-work evaluation remain distinct.

Only public synthetic case definitions, exact instrument text, recoded outcomes, validated aggregates and instructions may ship. No private generations, local settings, system identifiers or conversations.
