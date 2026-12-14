# Start with Unsaid

[Home](../README.md) · [Examples](examples.md) · [Host setup](integrations.md) · [MCP and hooks](reference.md) · [Research](../research/README.md)

## Try it in a conversation

1. [Download the skill](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-skill.zip). Extract it and copy the `unsaid` folder to your host’s skills directory. If your host only accepts instructions, paste the body of [SKILL.md](../skills/unsaid/SKILL.md).
2. Try *“Write an announcement about the new hours. We need to reach everyone before Monday.”* See whether the assistant can find the hours in the supplied material. If they are missing, it should ask for them and continue drafting the rest.
3. Give it the hours and request the announcement alone. Check the actual output for the correction and the requested format.

For shared repository rules, merge the marked block from [AGENTS.md](../integrations/AGENTS.md) into the existing file. Avoid duplicate copies. Both text options depend on the host following them. Use the plugin for persistent settings or an inbox.

## Run the local plugin

Extract the [plugin](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-plugin.zip) into its own folder. Keep the folder in place. Use a POSIX system with Python 3.9 or later. The following commands run in the extracted folder using the standard library.

```sh
python3 -B -m unsaid setup --tier1-mode off
python3 -B -m unsaid analyze "Draft the report and send it to the client." \
  --stage execution --tier1 off --json
```

The first command disables the optional model critic. The second returns a decision for the send with `action` set to `gate_action`. Check `dependent_action` for what to hold and `effective` for the applied settings. The host can still draft the report. Analysis has no mail access.

## Choose when to ask

Set up your profile once in the workspace where the host will run Unsaid.

```sh
python3 -B -m unsaid preferences setup
python3 -B -m unsaid preferences show
```

Choose defaults, customize, or defer. Review and confirm before saving. Use `python3 -B -m unsaid preferences edit` to revise an existing profile. Press Enter to keep a selection. A complete version 1 profile can also be imported with `preferences set --file profile.json --confirm`.

| Stage | Example of a choice the host should check |
| --- | --- |
| `intake` | Will readers present this work or use it on their own? |
| `execution` | Which of two conflicting sources should determine the date? |
| `delivery` | Has the final recipient been authorized? |

Set these independently at each stage.

- **Threshold** · `low` surfaces the most optional detail. `medium` is the middle setting. `high` minimizes interruptions. Required decisions and permissions still apply.
- **Strategy** · `practical` uses context. `detailed` adds local checks. `research` also allows authorized sources. The host performs those checks.
- **Ownership** · Assign low, medium and high impact choices to the agent or yourself. A user-owned choice that evidence cannot settle comes back to you. Delegation cannot authorize an irreversible action.

Once saved, include `--stage` on each analysis. The profile takes precedence over caller sensitivity and strategy. The local ledger, its memory export and the profile default to `.unsaid/` in the working directory. Keep this directory private. A host running in a different workspace may see different settings.

## Human channels

Use the session until you have verified the chosen channel. For a host that enqueues questions, inspect its pending work or run the local watcher in a second terminal.

```sh
python3 -B -m unsaid pending --job report
python3 -B -m unsaid watch --job report --loop
```

Stop the watcher with Ctrl+C. For a manual reply, substitute the actual job, decision and revision from the queue.

```sh
python3 -B -m unsaid reply --job report --decision send_scope --revision 1 --text "Sam, PDF"
```

A reply affects only that revision of that decision. Corrections create a new revision. Pending work and independent work can coexist if the host respects those boundaries.

Desktop alerts require OS support. Telegram needs a separate running relay, network access, private credentials and explicit chat and sender IDs. Inspect `python3 -B -m unsaid telegram --help` locally. Installation sends nothing. Check receipt before relying on a relay.

[Connect a host →](integrations.md)
