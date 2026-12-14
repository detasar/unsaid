# When the goal is clear and the preference is missing

**Unsaid · Study 08 · 14 December 2026**

The station changed the departure platform from 3 to 7. Both people asking for an announcement wanted passengers to reach the right train. One announcement would run through a voice system that skipped digits. The other would appear on a board that highlighted numerals. A question about purpose could earn the same answer from both people and leave the writer guessing.

A more useful opening in this situation was **“What one thing should I get right for this to work for you?”** When the relevant difference is already apparent, a shorter contrast about the playback medium may be easier to answer. We tested the first formulation. The second is a design suggestion.

## The result that changed our direction

The initial idea was to have the assistant imagine possible rejection, forecast rework and devise a tailored question. That method failed our selection rule. A brief, open question often recovered a useful detail without guessing in advance which aspect the person cared about. A significant limitation remains. Our fictional owners already had a relevant detail available. We do not know how much work it would take a person to articulate one.

The main study held back three owner situations for each of 16 English or Turkish requests. The four actors made 64 question decisions per method. The same decision applied to all three possible owners. Each actor then chose from three texts or design plans. A fixed acceptance matrix scored 192 choices per policy. A separate writing study removed the answer menu.

| Policy | Asked /64 | Accepted /192 | Edit | Reject | Mean fit /2 |
|---|---:|---:|---:|---:|---:|
| B · Proceed silently | 0 | 64 | 43 | 85 | 0.891 |
| R · Simple question rule | 36 | 106 | 36 | 50 | 1.292 |
| V · Anticipate rejection and rework | 49 | 100 | 36 | 56 | 1.229 |
| G · Ask about purpose on V's turns | 49 | 142 | 20 | 30 | 1.583 |
| S · Let the actor pick a question | 49 | 113 | 29 | 50 | 1.328 |
| I · Ask about the single priority on V's turns | 49 | **159** | 13 | 20 | 1.724 |
| P · Give the whole situation | 0 | 191 | 0 | 1 | 1.990 |

P has privileged information. It tests whether the options were distinguishable. I was added in an [exploratory extension](ROBUSTNESS.md). The headline comparison for the [original plan](PROTOCOL.md) remains **100 versus 106**. V improved 18 cases and worsened 24 relative to R. The net was −3.1 percentage points with a family bootstrap interval of −8.3 to +3.1 points. V also interrupted more often, had lower mean fit and lost acceptance on three actors. We did not promote V.

### How the actors differed

Each cell counts immediate acceptances out of 48. The last column shows the number of underlying requests where R and V asked out of 16. G, S and I shared V's trigger.

| Actor | B | R | V | G | S | I | P | R / V questions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | 16 | 30 | 28 | 37 | 32 | 41 | 48 | 12 / 13 |
| GPT-6 Luna | 16 | 16 | 22 | 33 | 22 | 37 | 47 | 0 / 11 |
| GPT-6.1 Terra | 16 | 30 | 22 | 32 | 25 | 36 | 48 | 11 / 10 |
| Gemini 4 Hydrogen Medium | 16 | 30 | 28 | 40 | 34 | 45 | 48 | 13 / 15 |

In the English half I earned 69/96, G earned 67 and V earned 46. In the Turkish half the counts were 90, 75 and 54. The families differed between languages. Fifteen of the 17 extra I successes relative to G came from the Turkish tasks. A conclusion about language ability would require translated pairs.

## Why the same question budget produced different results

At the same 49 interruptions, G asked what the recipient needed to be able to do. V often guessed a narrower topic. For instance, specifying a delivery category could leave the dashboard's operational purpose open. G recovered 42 additional acceptances across 192 cells, including 48 wins and six losses. The gain was 21.9 percentage points, with a paired family interval of 10.9 to 33.3 points.

One possible explanation is simply that a broad question was easier for the synthetic owner to answer. Gemini 4 Neon proposed splitting the results by whether each question actually earned an answer. There were 147 opportunities for a reply. In the remaining 45 cases both policies used the same silent choice.

| Usable answer | Cells | Purpose G accepted | Tailored V accepted |
|---|---:|---:|---:|
| Both questions | 55 | 53 | 55 |
| Purpose only | 65 | 65 | 21 |
| Tailored only | 14 | 7 | 7 |
| Neither | 13 | 2 | 2 |

The entire net advantage of G came from cells in which only G got an answer. In the English subset where both were answered, the counts were 23 and 24. In Turkish they were 30 and 31. Those 55 observations correspond to just 29 distinct family-owner combinations. This split is descriptive. Selecting cases on a consequence of the question can bias a causal comparison.

I earned a usable reply in 146 of 147 opportunities. G earned 120. Among 119 jointly answered cells, I was accepted 119 times and G 117 times. Of the 17 net gains, 15 came from 27 cells in which only I got an answer. Across all observations I won 17, lost zero and tied 175 against G. The exploratory paired interval was +2.1 to +17.2 points. With the other responder assignment, the total advantage shrank to five and jointly answered results tied at 118/121. A real person may be less ready to name the decisive constraint than either simulator.

### Why an extra selection step fell short

S saw the distinct valid candidate questions without their origins. At 48 calls with a choice, it never selected the fixed purpose question. The one recorded G selection was a forced fallback. S took V in 31 decisions, R in 16 and their identical wording once. Its score was 113. A retrospective selector taking the best of R, V and G over all three owners of each request would have scored 150. S tied that best local score on 25 of 49 decisions. The gap is a diagnostic, since the live selector never sees the future replies. I was outside this candidate set.

## The cost of asking

On the 34 decisions where both R and V asked, the corresponding 102 owner outcomes yielded 74 acceptances for R, 62 for V, 88 for G, 73 for S and 100 for I. V alone triggered on 15 more decisions. R alone triggered on two. Neither asked on 13.

We then spent **exactly R's 36 opportunities** on G or I. The [smaller-budget analysis](LOW-BUDGET.md) reused identical observations and filled the two missing decisions with fresh selections from Terra. All other opportunities stayed silent.

| Same 36 interruptions | Accepted | Edit | Reject | Accepted with alternate responder |
|---|---:|---:|---:|---:|
| R's own question | 106 | 36 | 50 | 112 |
| Purpose | 121 | 29 | 42 | 122 |
| Single priority | **133** | 25 | 34 | 129 |

The priority version won 28 and lost one against R. The gain was 14.1 percentage points, with a descriptive paired interval of 7.8 to 20.8 points. Astra went from 30 to 39, Terra from 30 to 37 and Hydrogen from 30 to 41 out of 48. Luna remained at 16. Its R trigger never opened. Better wording cannot help a person who is never asked.

Random thinning of V's opportunities to 36 would give expected acceptance counts of 90.4 for V, 121.3 for G, 100 for S and 133.8 for I, compared with R's observed 106. This calculation uses random skipping. The preceding table uses observed R triggers. At 25% and 50% additional random nonresponse the expected counts for I at 49 opportunities are 135.25 and 111.5. G falls to 122.5 and 103. These projections use the silent option as fallback. They do not estimate actual response rates. G and I averaged 10 words per question versus 12.5 for V and 15.4 for R. Usable simulated replies to I averaged 7.31 words against 5.98 for G. The apparent simplicity of asking for a priority may shift work to the person.

**How fragile is the advantage?** Relative to the silent 64, I added 95 acceptances and G added 78. Losing 17 of those 95 net gains, about 18%, would erase I's advantage if G stayed fixed. This assumes additional random loss for I alone with the same fallback. It gives a reason to measure effort in the next study. It is not an observed dropout rate.

## Stress tests and measurement defects

- The planned four-family swap changed R from 28 to 27, V from 25 to 28, G from 34 to 35, S from 30 to 30 and I from 39 to 39 out of 48. Extending the swap to all families gave 112, 110, 146, 118 and 151 respectively out of 192. With Luna alone as responder, G and I scored 136 and 151. With Terra alone they scored 152 and 159. Identical replies were shared across actors.
- The literal responder sometimes labeled a single choice as a bundle. V had 59 unknown, 13 bundled and six mechanically excluded outcomes. Two Turkish proposals used a second question mark to offer examples of the same choice. The frozen screen excluded them. Even assigning all six outcomes their most favorable grade could raise V only to 104, below R's 106. The worst case would be 98. We retained the actual 100.
- Under the original control definition, R interrupted on 3/32 specified requests and V on 14/32. Both respected all 32 explicit delegations. A manual review of all 17 interruptions found no direct reversal of the specified direction. Eleven involved schedules, locations or exhibition content, three concerned a programming language, and the remaining three concerned age, proposal scope or recipe scope. These details can matter. The control measured extra contact more cleanly than unnecessary contact.
- In F08 no V actor asked. The four actors shared each of their silent picks across the three owners, giving I and G only 4/12 despite P earning 12/12. Tailoring an opening line to a customer's mood remains a real failure case for this trigger.

## Decision

Keep the installed policy. Offer a separate [experimental skill](unsaid-priority/SKILL.md) for reversible work. Use a single priority question when context has run out and the model cannot name the decisive detail. If the decisive contrast is already known, asking that contrast directly may be easier. The study has not demonstrated that people prefer the open formulation. The next test should let people decline, defer, send a reference or say that they have no preference. Record time to reply, interruptions, concrete revisions and actual acceptance.

[Read the free-writing results](WRITING.md) · [Inspect the methods](METHODS.md) · [Reproduce the tables](README.md)
