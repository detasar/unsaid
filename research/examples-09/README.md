# Unsaid 09 · Two small examples, one meaningful difference

When someone struggles to describe a preference, it can be easier to react to a tiny preview. Make two equally plausible versions of the same thing. Change **one decision** a person could recognize. Give them a way to reject both.

> **A** &nbsp; Should we run later trains?  
> **B** &nbsp; We should run later trains  
>
> Which feels closer? Either, neither or a short correction is welcome.

A vote for A supports trying a question on the next slide. It says little about the color palette, use of motion or the reader's broader preferences.

[Read the results](RESULTS.md) · [See the writing test](WRITING.md) · [Methods](METHODS.md) · [Journal](LOG.md)

## The decision

In one simulation the previous priority question received no usable words on 27 of 64 occasions. Across four actors, the assistant chose an acceptable new item **52/108** times using the silent draft, **78/108** with one sample and **84/108** with a pair differing in one property. In a choice-only replay the pair kept 77 successes. The other simulator could always describe its preference and benefited more from the priority question.

The actors' own generated pairs tied one editable sample on a separate writing check, 110/128 each. This evidence supports a limited trial when words are difficult. The original criterion for a general replacement failed. No person took part in this study.

## Try the skill

Copy the [unsaid-samples folder](unsaid-samples/SKILL.md) into a supported skill directory with its metadata. Invoke it with `$unsaid-samples` in a fresh session. For example, ask for a reusable presentation opening and say that it is hard to put the desired tone into words. A useful comparison changes the rhetorical choice while keeping the content and quality stable.

The skill offers guidance for reversible drafts. It supplies no server, private history, persistent settings or external delivery. Keep an existing router in charge of whether a question should be asked. A weak comparison should never become a permanent preference or a permission grant.

## Run locally

Use Python 3.9+ and the standard library from this directory in the repository or lab archive. No model subscription or credentials are needed for the recount.

```sh
python3 -B recount.py
python3 -B test_study.py
python3 -B demo.py --family F04
python3 -B demo.py --family F11 --threshold high
python3 -B demo.py --pending
```

The demo passes one prebuilt comparison to the existing Unsaid router using a temporary inbox. It does not contact a user. The evidence is scoped to the [controlled plan](PLAN.md), [generation plan](GENERATION.md) and [second-item check](CONTRAST.md).

[Source and data checksums](SHA256SUMS.txt) · [Prior study](https://github.com/detasar/unsaid/tree/1627c34e7bc086aeb3a808db53d1b680ec343e92/research/questions-08)
