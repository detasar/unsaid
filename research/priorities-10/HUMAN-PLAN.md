# Human rating analysis plan · 15 December 2026

Question: Given a shared set of criteria for the same request, which one would be most useful to resolve for a new individual? Lock after inspecting schema, counts and missingness, before comparing rules. No model reads this material. No participant text or identifiers enter the shared experiment.

Use OpenAI CoVal v2, full rubrics, pinned by SHA-256. Use criteria with at least six distinct raters. Keep prompts with two or more such criteria and at least six raters in common across them. Use just the shared raters. Do not match anyone across prompts. Report all exclusions. Collapse repeated ratings by the same person on the same criterion by arithmetic mean. Treat the magnitude of a signed rating as a proxy for the cost of doing the opposite. Signs concern including or avoiding that behavior. Values are ordinal in practice, so also analyze unit loss on the same defaults.

Leave one rater out inside each prompt. From the others, use the sign of the sum as the provisional decision on each criterion. A tied default has half the loss on either side. For a single idealized contact, assume we can learn only the held-out person's direction on one criterion. Estimate the avoidable mismatch on that criterion. Other decisions stay unchanged.

Compare a random criterion, greatest mean absolute importance, greatest sign split (smaller side by headcount), greatest empirical loss without a reply (smaller side by total absolute weight) and the hindsight best. Average all maximizing choices on ties. Include a sensitivity with no question if all criteria have zero estimated default loss. Also report how often people disagree about the sign and how often their highest-magnitude sets have no common item. No statistical inference about named individuals.

Primary contrast is empirical loss versus importance. Compare to sign split separately. Average within prompt then across prompts. Report mean units averted, fraction of total default loss and a paired 95% descriptive interval over prompts for differences, 5,000 resamples with seed 1010. Repeated raters across prompts could correlate estimates. Multiple criteria need not be independently actionable. Ratings are elicited judgments. No observed question, change in satisfaction or causal effect is available.

[Dataset card and citation](https://huggingface.co/datasets/openai/coval/blob/eec757bc2949be0be096283dba32e0f3330cecef/README.md) · [CoVal methods](https://openai.com/safety-alignment/coval/)
