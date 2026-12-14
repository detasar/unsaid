# ![Unsaid — Find the choice that changes the work.](docs/unsaid.svg)

[Quickstart](docs/README.md) · [Examples](docs/examples.md) · [Hosts](docs/integrations.md) · [Research](research/README.md)

Unsaid helps an AI assistant notice when two good answers would serve different needs. It checks available evidence, asks one focused question when your choice matters, and keeps independent work moving.

> **You**　Make a presentation about the pilot for Friday’s board meeting.
>
> **Assistant**　What will the board do with the results? I’ll check the figures in the meantime.
>
> **You**　They’ve approved the rollout. Now they need to choose the first two sites.

That answer changes the opening slide, the evidence and the recommendation. A polished recap would have missed the point. [See when to ask and when to stay quiet →](docs/examples.md)

## Choose a download

**0.2.0 · Experimental**　Start with the skill for a single assistant.

| Download | Use it when you want… |
| --- | --- |
| [Skill ZIP](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-skill.zip) | Instructions you can copy into a supported assistant. |
| [AGENTS.md ZIP](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-agents-md.zip) | Shared guidance to merge into a repository’s existing rules. |
| [Plugin ZIP](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-plugin.zip) | A local detector, saved preferences, pending decisions, hooks and MCP tools. |

[Verify checksums](dist/v0.2.0/SHA256SUMS.txt) · [Read the skill](skills/unsaid/SKILL.md) · [See what each host supports](docs/integrations.md)

## Start locally

Unzip the plugin into an empty folder. From that folder, run this offline check with Python 3.9+.

```sh
python3 -B -m unsaid analyze "Draft the report and send it to the client." \
  --stage execution --tier1 off --json
```

Look for `gate_action` on the send. The draft can proceed. This command only analyzes the request.

<a id="connect-your-host"></a>
<a id="human-channels"></a>

[Set preferences for each stage](docs/README.md#choose-when-to-ask) · [Connect your host](docs/integrations.md) · [Handle replies](docs/README.md#human-channels)

## Limits and evidence

The example above illustrates the intended conversation. The local English and Turkish detector can miss subtle preferences. Instructions rely on your assistant. The host controls permissions and delivery.

**Can a model find the decisive preference before showing examples?** [Study 10](research/README.md) tested four models on 64 paired tasks. Its experimental skill remains separate from the downloads above. The comparison with the previous research version was inconclusive.

[Release diagnostics](eval/results/UNSAID_020_DIAGNOSTICS.md) · [Research archive](research/README.md#study-guide)

## Development

[Contributing](CONTRIBUTING.md) · [Repository map](CONTRIBUTING.md#repository-map) · [Tests](tests/README.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)
