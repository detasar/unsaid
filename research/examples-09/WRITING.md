# Can the assistant invent a useful contrast?

We tested the exact [Unsaid Samples instructions](unsaid-samples/SKILL.md) separately from the controlled pairs. In the writing test the actors created the samples, received a response about them and wrote **new text from scratch**. The transfer menu was hidden throughout. Four actors × eight tasks × four private rules gave 128 evaluations per policy. Terra supplied replies. Luna and Terra judged the finished texts in separate sessions, blind to the actor, exchange and condition. Both had to accept.

## Writing a new item

| Writer | Silent | Priority | One generated sample | Two generated samples | Two samples, choice only |
|---|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | 15 | 32 | 30 | 30 | 20 |
| GPT-6 Luna | 15 | 28 | 23 | 24 | 16 |
| GPT-6.1 Terra | 15 | 31 | 26 | 25 | 18 |
| Gemini 4 Hydrogen Medium | 15 | 31 | 31 | 31 | 19 |
| **Total /128** | **60** | **122** | **110** | **110** | **73** |

The two-example method won five cases against a single example and lost five. It won three against the priority question and lost 15. Removing the comment from the pair gave 37 fewer acceptances. In 38 comparisons the comment-enabled condition succeeded where choice alone failed. The opposite occurred once. All 32 original priority replies in this subset contained words. This extension tests a simulator able to explain preferences and cannot stand in for someone who cannot.

Terra accepted 62, 123, 114, 112 and 77 outcomes across the five columns. Luna accepted 60, 122, 110, 110 and 73. They agreed on 228/235 distinct artifact-test pairs. Sharing a grade for identical text and tests prevents one repeated draft from acquiring contradictory verdicts. Agreement still allows shared errors.

### Where two examples lost the signal

For a function name, the examples sometimes contrasted a naming convention and sometimes a verb. Both can affect future code. In contrast, changing one invitation verb can leave unresolved whether a button should speak for the visitor or address them. A person can reasonably like both or reject both. The skill offered examples on 32/32 open requests and 0/32 explicit delegations. This checks behavior under direct instructions. There was no automatic activation test.

The original screen accepted 30/32 pairs. It case-folded strings before checking for duplicates, which removed two capitalization-only contrasts on product labels. We preserved the exclusions and reused the silent draft. Those eight owner outcomes accounted for four acceptances. Even perfect results on all eight would bring the two-example score only to 114, below the priority condition's 122. The lower bound is 106. The [offline proposal helper](demo.py) retains meaningful case differences.

Of the 120 owner evaluations that received a pair, 55 produced A or B, 20 produced both and 45 produced neither. Forty-seven included a comment. The pair could prompt a helpful correction even when neither option was right. Keeping that exit matters.

## A second test of the generator

Gemini 4 Neon suggested testing whether the examples would lead to different decisions on a second item. It also warned that dramatic contrasts could increase apparent certainty without revealing the relevant preference. We added that self-check to one arm and ran both instructions on the other eight families. The probe used only the choice, with an abstention falling back to the original reversible selection. Four different hidden owners saw each generated pair.

| Measure | Skill | Skill plus future-use check |
|---|---:|---:|
| Structurally valid pairs /32 | 32 | 32 |
| A or B responses /128 | 63 | 77 |
| Opposite owners picking opposite sides /64 | 20 | 22 |
| New choices accepted /128 | **81** | **81** |
| Astra /32 | 21 | 22 |
| Luna /32 | 20 | 20 |
| Terra /32 | 18 | 20 |
| Hydrogen /32 | 22 | 19 |

The modified instruction won 16 and lost 16, with 96 ties. The paired family interval ran from −5.5 to +5.5 percentage points. More clicks did not buy more accepted work. The distributed skill keeps the shorter instructions. The separate [amendment](CONTRAST.md) and [tested wording](contrast.py) document the negative result.

## Next falsifiable question

Can the assistant establish **which difference matters** before choosing the two fragments? A useful trial would hold the user's time budget constant and compare a single editable preview with a pair selected using a concrete signal about intended use. Measure whether the person keeps the result after the content changes. Keep “either”, “neither”, a reference and a skip available. Record actual reading time, corrections and revisions with informed consent. A quick click alone would not settle the question.
