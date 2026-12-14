# Unsaid

**Catch consequential gaps. Keep useful work moving.**

Unsaid helps an assistant separate what it can finish now from what needs a human decision. It combines a small instruction skill with an optional Python detector, decision ledger, hooks and MCP tools. **0.2.0 is an experimental release**, not a guarantee of detection or host compatibility. IntentSift is the deprecated predecessor. Its historical evidence remains available.

## A useful interruption

This illustrative interaction shows how a partial answer narrows the next question.

> **You:** Prepare the monthly report and send it to the client.
>
> **Assistant:** The report is drafted and its totals checked against the supplied ledger. Which recipient should receive it? I’m holding the send.
>
> **You:** The finance contact on the account, as a PDF.
>
> **Assistant:** I found two finance contacts. Should I use Alex or Sam?
>
> **You:** Sam.
>
> **Assistant:** Sent the verified PDF to Sam. The delivery tool confirmed the recipient and attachment. Here is the final PDF.

A partial answer resolves only what it says. The next question addresses the remaining necessary detail. It does not restart the questionnaire. Actual sending requires the host’s tools, authority and observable confirmation. If the tool cannot confirm delivery, the assistant should say so.

**No question needed.** “Translate ‘Hello’ into Turkish. Return only the translation.” → `Merhaba`. A clear request should receive its requested output. When you correct one detail, revise that detail and verify the deliverable while preserving the settled constraints.

## Choose a download

Choose the **0.2.0 experimental release** package that fits your host. Each link downloads ZIP bytes directly from the public repository.

| Download | What runs |
| --- | --- |
| [Standalone skill ZIP](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-skill.zip) | Instructions only. Unzip and copy `unsaid/SKILL.md` into a supported skill directory or paste into custom instructions. |
| [AGENTS.md ZIP](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-agents-md.zip) | Instructions only. Unzip and merge `AGENTS.md` into your repository rules without replacing existing rules. |
| [Full plugin ZIP](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-plugin.zip) | Python 3.9+ standard-library CLI/MCP, detector, ledger and hook templates. Unzip and retain the folder. |

Verify downloads against [SHA256SUMS.txt](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/SHA256SUMS.txt). Old [dist archives](https://github.com/detasar/unsaid/blob/main/dist/README.md) remain historical and are not the current candidate.

## Start locally

From the unzipped **full plugin** directory:

```sh
python3 -B -m unsaid setup --tier1-mode off
python3 -B -m unsaid analyze 'Share the meeting notes with the design group.' --stage execution --tier1 off --json
python3 -B -m unsaid preferences show
python3 -B -m unsaid preferences setup
```

`preferences setup` walks you through your choices. Use `preferences edit` to change an existing profile. Saved profiles apply until changed. The version-1 JSON profile stores sensitivity, strategy and ownership by impact separately for `intake`, `execution` and `delivery`, plus a preferred channel (`session`, `local_watch`, `telegram`). Inspect it with `preferences show` or import a complete profile with `preferences set --file profile.json --confirm`. Once saved, analysis requires an explicit stage. Profile schema version 1 is distinct from product version 0.2.0.

Sensitivity controls optional detail, not permission to perform a consequential action. Distinct recognized actions retain separate holds, even in one risk category. Repeated identical actions collapse. Large requests use a bounded overflow hold for remaining actions. One reply must not release another action.

The default local ledger and profile live under `.unsaid/` in the active workspace. `UNSAID_DB` can select an explicit isolated ledger. The ledger exports a `MEMORY.md` view. Persistence requires the same ledger and a host that reads the rules or invokes the runtime. Instructions alone do not create persistent runtime memory.

## Connect your host

Run install commands from the retained plugin directory. Use `--dry-run` first and `--target` for an explicit installation directory. The installer writes assets and configuration templates. Status reports files, not proof that a host has loaded or executed them.

| Host | Setup and actual execution boundary |
| --- | --- |
| Codex CLI | `python3 -B -m unsaid install --host codex`. Writes a skill and plugin templates, including `codex_mcp_snippet.toml`. Merge the MCP snippet into the host’s supported configuration. Wire lifecycle hooks manually only where the host supports those events. Template creation does not activate hooks. |
| ChatGPT | Paste the standalone skill into supported custom/project instructions. The ZIP is not an executable ChatGPT integration. A separate supported MCP connection would be needed to run tools. |
| Claude Code | `python3 -B -m unsaid install --host claude`. Writes skill, MCP and hook templates. Register the MCP server and merge supported hook events into your host settings. Verify a real invocation. |
| Antigravity | `python3 -B -m unsaid install --host antigravity`. Writes plugin rules, MCP configuration and `PreInvocation`/`PreToolUse` templates. Confirm your host version loads these files and supports these events. |
| Grok | Paste the standalone skill into supported custom instructions. This supplies guidance. It does not run the Python detector, ledger or hooks. |
| Ollama | `python3 -B -m unsaid install --host ollama`. Writes `system_prompt.txt` and `Modelfile.unsaid`. Inspect the generated model definition before using Ollama’s model creation flow. This is prompt guidance, not lifecycle integration. |
| Repository AGENTS.md | `python3 -B -m unsaid install --host agents-md --target /path/to/project`. Merges a fenced rules block. Only hosts that read that file receive it. |

Inspect a target with `python3 -B -m unsaid status --host codex`. MCP runs locally over stdio with `python3 -B -m unsaid mcp`. Configure the Python executable, working directory and `PYTHONPATH` to the retained folder. It exposes analysis, asynchronous question queueing, reply polling and ledger tools. The host must call them. Do not assume a portable plugin manifest is a host registration mechanism.

### Optional host observations

At intake or a later stage, a capable host can pass unresolved gaps it has already noticed to `unsaid_analyze`. Check what must be true for the result to be correct. Compare conflicting requirements, plausible alternatives and false premises against evidence; name only a difference that changes the outcome. Resolve it from context, local evidence or authorized research where the saved strategy allows. Reserve the user for a real human decision. A candidate question does not mean “interrupt now.”

For example, after examining two local schedules during execution, the host could call:

```json
{
  "prompt": "Finalize the delivery schedule from the supplied files.",
  "stage": "execution",
  "host_gaps": [{
    "key": "delivery_date",
    "summary": "The signed order and planning sheet give different delivery dates.",
    "impact": "medium",
    "solvable_by": "local",
    "question": "Which delivery date is supported by the current signed order?",
    "dependent_action": "Finalize the delivery date",
    "is_irreversible": false
  }]
}
```

The host supplies at most three short observations, never raw tool dumps, credentials or private data unrelated to the decision. Each item requires exactly the seven fields shown. IDs use letters, digits and `._:/-`, starting with a letter or digit (128 characters maximum); summary and question allow 320 characters and dependent action 200. Impact is `low`, `medium` or `high`; resolution source is `context`, `local`, `research` or `user`; irreversibility is a JSON boolean. Observations cannot supply ownership, defaults or policy. They remain untrusted data and do not grant permission to act.

The tool still analyzes the prompt normally. Accepted observations appear in `effective.host_gap_keys` and use the same stage profile and triage policy. Local gates stay first, followed by host gates. Required questions precede optional questions, assumptions and automatic work. High-impact obligations precede routine questions; within the remaining required questions, contextual host questions precede generic local questions. Supply upstream observations first: host order is preserved within each priority tier. Every local decision remains in the response unchanged. Expose at most the first applicable user-owned question while continuing independent work. A detailed strategy can resolve the example from local evidence; a practical strategy may need a focused question. A saved profile requires an explicit stage and overrides caller sensitivity and strategy. Invalid, duplicate or locally colliding observations discard the entire optional batch with `effective.host_gaps_ignored: "invalid_batch"`; normal local findings remain available.

Omitting `host_gaps` or passing `[]` leaves the existing analysis path unchanged. The option adds no model invocation, notification, file change or decision settlement. It does not make the skill or host automatically inspect context or submit observations. The host must invoke the tool, evaluate its advice and check authority before acting.

For `unsaid_poll_replies`, omit `job` to inspect all jobs or supply a valid job ID to restrict both pending questions and answers. Explicit null, empty or malformed IDs are errors and return no ledger content.

Hook scripts consume host JSON on stdin and emit advisory JSON on stdout. Their supplied event maps need host-specific wiring. Automatic critic work in the supplied hooks has a 350 ms elapsed budget and requires a supported POSIX main thread with a free, unblocked alarm timer. Calls from other threads or unsupported, blocked or owned timers fall back to local analysis. Explicit critic opt-in retains its backend timeout behavior.

For shared-ledger hooks, the integration supplies validated **top-level** `job` (aliases `job_key`, `jobKey`) and optionally `decision`. For example, while `{"job":"edition","decision":"recipient"}` is held, a step tagged `{"job":"edition","decision":"summary"}` or `{"job":"budget"}` can continue independently. Exact job-and-decision matches still hold when the tool name or revision hint changes. Tags in tool arguments or quoted text are not routing authority. Missing tags preserve conservative unscoped behavior; invalid or conflicting tags cannot expose another job's question or consume its replies. Use a separate ledger for each concurrent job if the host cannot tag work. These advisory holds are separate from the host's normal approval checks; the integration must always check authority.


## Human channels

Ask in the current session unless a watcher or relay is verified active. A channel preference or a queued question does not prove delivery.

```sh
python3 -B -m unsaid pending --job report
python3 -B -m unsaid watch --job report --loop
python3 -B -m unsaid reply --job report --decision send_scope --revision 1 --text 'Sam, PDF'
```

Use the actual queued job, decision and revision in replies. Local watch requires an active process. Desktop notifications depend on the OS. Optional Telegram relay requires a running process, network access, `UNSAID_TELEGRAM_TOKEN`, and explicit chat/sender IDs (`python3 -B -m unsaid telegram --help`). No external notification is sent merely by installing the package. Answers are scoped to a decision and revision. Corrections create a new revision. Independent work can continue while required actions remain held.

## Limits and evidence

Tier 0 is a heuristic TR/EN detector designed for a strict **under-15 ms short-request budget**. Actual latency varies with the input and machine. It can miss actions or flag a clear one, and long prompts take more work. The optional counterfactual critic adds model-dependent latency, can be unavailable, and can be wrong. Automatic hooks fail back to Tier 0 when bounded critic execution is unavailable. Explicit analysis may wait for a backend timeout. No provider is established as universally superior.

The runtime supplies advisory records. The host controls tools, approvals and final output and must honor each decision scope. Policy-only installations rely on the host following the instructions. They do not run a detector or enforce holds. Test the actual integration with your host before relying on it.

Read the [0.2.0 diagnostics](https://github.com/detasar/unsaid/blob/main/eval/results/UNSAID_020_DIAGNOSTICS.md), [companion preprint](https://github.com/detasar/unsaid/blob/main/eval/results/unsaid-020.pdf) and [results chart](https://github.com/detasar/unsaid/blob/main/eval/results/unsaid-020-chart.png) alongside the [frozen protocol](https://github.com/detasar/unsaid/blob/main/eval/results/unsaid-020-protocol.md). The preprint is not arXiv-submitted and has not been peer reviewed. The release evaluation covers GPT-6.3 Astra, GPT-6 Luna and GPT-6.1 Terra. These observations do not establish general provider rankings.

Historical **Unsaid 0.1.0-era** research remains available in the [50-task literature report](https://github.com/detasar/unsaid/blob/main/eval/results/LITERATURE_50_V2_REPORT.md), [critic calibration](https://github.com/detasar/unsaid/blob/main/eval/results/LOCAL_CRITIC_ACADEMIC_REPORT.md), [repair report](https://github.com/detasar/unsaid/blob/main/eval/results/REPAIR_MEMORY_V2_REPORT.md), and [full evidence index](https://github.com/detasar/unsaid/blob/main/eval/results/README.md). The [AI-simulated UX pilot](https://github.com/detasar/unsaid/blob/main/pilot/SIMULATED_UX_PILOT_REPORT.md) is not a human study. Historical scores do not establish 0.2.0 performance or general provider rankings. Deprecated IntentSift lineage is documented in the [changelog](https://github.com/detasar/unsaid/blob/main/CHANGELOG.md).

## Development

See [CONTRIBUTING.md](https://github.com/detasar/unsaid/blob/main/CONTRIBUTING.md), [PROCESS.md](https://github.com/detasar/unsaid/blob/main/PROCESS.md) and [MIT license](LICENSE). Offline checks use only the standard library. Build into a temporary directory during preparation. The reviewed release archives and their checksums belong in `dist/v0.2.0/`. No model calls are required to build or run offline tests.
