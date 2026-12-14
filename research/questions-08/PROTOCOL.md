# One question when history runs out

Study 08 · Frozen before generation · 14 December 2026

## Hypothesis

A relevant question can leave the costly choice unresolved. When no reliable precedent is available, can the actor anticipate which short reply would change what it delivers? Compare two generators and two ways of spending the same interruption. Test impact on downstream selection. An earlier study motivated this work. Its scores do not enter this analysis.

## Design

Sixteen new synthetic requests in two languages. Each has three situations that are hidden at question time, three possible texts or plans hidden until delivery, and a fixed fit matrix. Equal weights within family and across families are design choices. Each request has a second version that either fixes a direction (K) or delegates discretion (D). Test questions on those controls without simulating outcomes. These tasks involve no external facts or irreversible actions.

Four actors in design.py, fresh contexts per stage. Shuffle IDs and order, separate languages and keep variants of one family apart within a model call. Each actor uses these policies on the same bare requests.

- B. No question. Share this pick across all three owners.
- R. A simple instruction to ask one short material question or proceed.
- V. Anticipate what a brief answer would change and how much rework it might avert. Allow silence.
- G. On V's interruptions, substitute a fixed open question about use. Preserve V's silences.
- S. On V's interruptions, choose one of the distinct valid R, V and generic questions in opaque order. Hide source and outcome. This costs another model step.
- P. Supply the entire owner situation as a diagnostic. It can be misunderstood, so it is not an oracle.

Each actor generates R and V independently. Neither sees the other question, the choices or the situation. The selector sees only the bare task and the candidate questions. A synthetic responder receives only one task, situation and question. Use Luna for odd and Terra for even family numbers, with no actor labels. Reverse the responder on F01, F06, F11 and F16 as a sensitivity check. Do not volunteer missing details. Use the same answer to the same question and owner. In fresh contexts the originating actor selects a supplied option in a stable shuffled order using only the brief and, if available, the question with short reply. Share identical inputs within actor. Use the silent pick if there is no usable answer. Score by lookup. Every recorded request for input costs attention even when unusable. Invalid or missing calls cannot establish success. Never reissue failed Ultra requests.

## Analysis fixed before generation

Primary endpoint is the fraction accepted unchanged (2) across 192 matched actor, family and owner cells, V minus R. Also report edit (1), rejection (0), mean fit and interruptions per 64 actor-requests, with K and D separate. Do not count three situations as three independent question decisions. Any nonempty text is an interruption. Reject questions over 24 words or with multiple question marks. Reject bundled answers marked MULTI, UNKNOWN, empty replies or replies over 12 words. No follow-up. Additional questions on K or D count as unwanted. No charge for B or P.

Advance V to further validation only if immediate acceptance rises over R, average fit rises, neither combined control interruptions nor bare interruptions increase, and no actor loses acceptance. To attribute a gain to wording, V must also surpass G in immediate acceptance. Compare S to V and G on the same budget. Treat S as exploratory. Report paired changes, per-actor and language splits, and a descriptive 95% paired percentile interval from 10,000 family resamples with replacement, seed 808. Keep all models and situations together. Estimate matched interruption performance by uniformly thinning each policy to the lower of R and V request counts using B for skipped queries. Model random nonresponse by giving up 25% and 50% of gains and losses. Compare against the best observed single candidate per actor and family averaged over its three situations, chosen retrospectively. This diagnostic uses outcomes unavailable to the model. No generalization to human preferences or open-ended production. All additional analyses are exploratory.
