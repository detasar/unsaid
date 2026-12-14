# Connect your assistant

[Home](../README.md) · [Quickstart](README.md) · [Examples](examples.md) · [MCP and hooks](reference.md)

The 0.2.0 installer writes local files. Your application determines which ones it reads. Choose the simplest route that meets your needs.

| I use | Start here |
| --- | --- |
| ChatGPT or Grok | [Copy the instructions](#chatgpt-and-grok) |
| A repository with AGENTS.md | [Merge the rules](#repository-rules) |
| Codex CLI, Claude Code or Antigravity | [Generate and inspect the templates](#host-templates) |
| Ollama | [Use the system prompt](#ollama) |

## ChatGPT and Grok

Copy the body of [SKILL.md](../skills/unsaid/SKILL.md) into a supported instruction field. Try the [clear translation and the ambiguous presentation](examples.md) in a fresh session. The instructions alone provide no executable tool, cross-session ledger or notifications. The plugin ZIP contains a local Python application and requires a separate compatible host connection to run tools.

## Repository rules

Merge the block from [integrations/AGENTS.md](../integrations/AGENTS.md) into your existing rules. With the extracted plugin you can preview a merge instead. Replace the sample target with the project folder.

```sh
python3 -B -m unsaid install --host agents-md --target /path/to/project --dry-run
```

Inspect the listed path first. Omit `--dry-run` to write the block and review the diff. Keep one Unsaid block. Check that your host reads that file.

## Host templates

From the [extracted plugin folder](README.md#run-the-local-plugin), preview the target paths. Replace `codex` with `claude` or `antigravity` as appropriate. To specify a directory, pass the same `--target` on each command.

```sh
python3 -B -m unsaid install --host codex --dry-run
```

If the paths are correct, write the files and inspect their status.

```sh
python3 -B -m unsaid install --host codex
python3 -B -m unsaid status --host codex
```

| Template | What to connect |
| --- | --- |
| Codex CLI · `codex` | Inspect `plugins/unsaid/codex_mcp_snippet.toml`. Merge its server entry into the settings your host reads. Check the working directory and interpreter. |
| Claude Code · `claude` | Inspect `plugins/unsaid/mcp.json` and `hooks.json`. Register the server and merge only supported event handlers. |
| Antigravity · `antigravity` | Inspect `rules/AGENTS.md`, `mcp_config.json` and `hooks.json`. Check support for `PreInvocation` and `PreToolUse` in your host version. |

Keep the extracted folder available. Generated launch commands refer to its files. The installer can offer optional profile setup in an interactive terminal. Inspect [how settings apply](README.md#choose-when-to-ask).

### Check activation

1. Confirm that the host lists the Unsaid MCP tools. Status only inspects files on disk.
2. Try [the read-only analysis example](reference.md#host-observations) in a test workspace. Check the returned stage and expected observation.
3. Try an unambiguous request. Confirm that no redundant question appears. Exercise a pending decision and check that unrelated work still proceeds.

If activation fails, check the Python executable, module path, working directory and registered events. Keep the normal host approvals enabled. To remove installed files, preview `python3 -B -m unsaid uninstall --host codex --dry-run` with your original host and target. Review manual configuration changes separately.

## Ollama

Run `python3 -B -m unsaid install --host ollama --dry-run` from the extracted plugin. Omit `--dry-run` to generate `system_prompt.txt` and `Modelfile.unsaid`. Read the prompt and check the base model in the template against your own approved installation before use. Generating these files runs no model. Prompt guidance alone supplies no event hooks or inbox.

[Read the integration contract →](reference.md)
