# Unsaid 08 · The question that changes the work

A request can be clear about the goal and silent about what would make the result acceptable. Before spending the user's attention, try answering the proposed question two ways. If both answers lead to the same draft, choose a more consequential difference or keep working.

When no reliable example settles the choice and the decisive detail is hard to name, try this.

> What one thing should I get right for this to work for you?

On a synthetic test with **the same 36 opportunities to ask**, switching from a model's own question to this priority question raised first-pass acceptance from **106/192 to 133/192**. A different simulated responder assignment gave 112 and 129. The more elaborate question generator failed the original comparison. The priority result is exploratory. We have no measurements of real user satisfaction or fatigue.

[Results](RESULTS.md) · [Free writing and actual skill](WRITING.md) · [Methods](METHODS.md) · [Study log](LOG.md)

## Try it

Download the [experimental skill](unsaid-priority/SKILL.md) with its containing folder and put the folder in your host's skill directory. For Codex the directory is `~/.codex/skills/`. In a new session you can invoke it with `$unsaid-priority`. It is an opt-in prototype. It does not install a server, collect user data or replace a saved profile.

**Example.** A team wants a dashboard. If the use is unknown, a priority question can uncover the need to intervene on late shipments. If the brief already specifies dispatch, use that fact. An unresolved choice might now be whether the dispatcher needs the next urgent stop or an overview of the route. If those actions share one adequate view, build it. A complete brief or explicit delegation should pass without a preference question.

The fixed questions and the skill were tested separately. The exact skill proposed a question on 32/32 open variants and stayed quiet on 30/32 settled variants. That is a decision check. The acceptance numbers above belong to the controlled wording test. The installed Unsaid runtime and the historical studies are unchanged.

## Reproduce offline

Use Python 3.9 or later and the standard library. From this folder in the repository or the lab archive, run the following commands.

```sh
python3 -B recount.py
python3 -B test_study.py
python3 -B demo.py --language tr
python3 -B demo.py --threshold high
python3 -B demo.py --state pending
```

The first command rebuilds the tables. The demo passes a synthetic observation through Unsaid's real local router using a temporary inbox. Try `--state evidence`, `--state delegated` or `--stage execution`. It never contacts a recipient. The scripts provide offline replication of the arithmetic and decision examples. The study excludes raw model traffic and credentials.

[Checksums](SHA256SUMS.txt) · [Main plan](PROTOCOL.md) · [Writing plan](TRANSFER-PLAN.md) · [Responder swap](ROBUSTNESS.md) · [Smaller budget](LOW-BUDGET.md) · [Exact skill check](SMOKE.md)
