# Unsaid

**0.5.0 experimental candidate.** Unsaid helps an assistant choose which unresolved decision merits asking now while independent work continues. The host notices contextual gaps. One local, model-neutral boundary routes them using the person's saved policy. Facts, reversible preferences and permission remain distinct.

Start with the choice the assistant is about to make for someone. A plausible default can still require revision. Compare two credible uses of the brief and check whether the same result works unchanged. Imagine what the person can do with each and which difference would make them reject one. Check evidence, examples and prior answers. If one result works for both, proceed. Report even a minor unresolved preference with its actual impact. The saved policy decides whether to interrupt. A user can give a reference or choose between two outcomes. Explicitly delegated work proceeds.

The standalone skill applies this policy without tools. The full plugin adds a local Python 3.9+ standard-library MCP server, private ledger and optional channels. It calls no second model on the contextual route. The host remains responsible for observation quality, evidence, authority and verification.

## Try 0.5.0 · experimental

[Download the skill](https://raw.githubusercontent.com/detasar/unsaid/codex/unsaid-0.5-study/dist/v0.5.0/unsaid-skill.zip) · [Full plugin](https://raw.githubusercontent.com/detasar/unsaid/codex/unsaid-0.5-study/dist/v0.5.0/unsaid-plugin.zip) · [AGENTS.md](https://raw.githubusercontent.com/detasar/unsaid/codex/unsaid-0.5-study/dist/v0.5.0/unsaid-agents-md.zip) · [Verify SHA-256](https://raw.githubusercontent.com/detasar/unsaid/codex/unsaid-0.5-study/dist/v0.5.0/SHA256SUMS.txt)

Suppose someone asks for a slide showing a change in operating cost. A speaker can explain a single large number. A reader opening a forwarded deck needs the comparison, dates and units on the page. One useful question is **“Will someone present this live, or should it make sense on its own?”** If the brief already says, use that answer. While waiting, verify the calculation. Ask for a reference only when seeing the intended result would settle a remaining choice.

[Read the controlled study](https://github.com/detasar/unsaid/tree/codex/unsaid-0.5-study/research/v0.5.0) · [Inspect the 28 original misses](https://github.com/detasar/unsaid/blob/codex/unsaid-0.5-study/research/v0.5.0/ROOT-CAUSE.md)

The same request was tested against two different owner needs. The report separates a relevant question from a usable delivery and counts interruptions on supplied, delegated and shared requirements. The study used synthetic tasks and automated readers. Installer archives exclude research records. The reviewed distribution and the source branch use the same policy.

## Start locally

From this checkout, or a retained locally built and extracted full-plugin folder:

```sh
python3 -B -m unsaid setup --tier1-mode off
python3 -B -m unsaid preferences show
python3 -B -m unsaid preferences setup
python3 -B -m unsaid mcp
```

Human setup is opt-in: defaults, customize or later. `preferences edit` changes an existing profile. `preferences set --file profile.json --confirm` imports a complete confirmed profile. Existing version-1 profiles store sensitivity, strategy and impact ownership separately for `intake`, `execution` and `delivery`, plus preferred `session`, `local_watch` or `telegram` channel. Settings persist until changed. Product version and profile schema version are separate.

The ledger and profile default to the active workspace's `.unsaid/`. `UNSAID_DB` selects an isolated ledger. Use distinct jobs for new tasks or revisions of the overall deliverable, and new decision revisions for changed questions/actions. Never carry authorization forward merely because an old answer exists. Instructions alone provide no persistent memory or notifications. Do not store guessed user traits.

## Connect your host

The recommended installation is **skill + MCP**. Copy [skills/unsaid/SKILL.md](skills/unsaid/SKILL.md) into a supported skill directory, or merge [integrations/AGENTS.md](integrations/AGENTS.md) into existing repository instructions. Choose the registration that matches your host's task lifecycle.

### Give the host the exact call shape

Some host sessions expose the tool name without enough detail for the model to form a valid call. From the extracted plugin, run **one** of these commands to print the matching policy and argument list. Use the output once as the host instructions in place of the standalone policy. The command exits without starting a server, reading your profile or printing your job ID. Launch the server separately with the matching mode below.

```sh
# Dedicated task
python3 -B -m unsaid mcp --route-job task-7f2c9a --print-policy

# Full multi-job server
python3 -B -m unsaid mcp --print-policy
```

A valid call proves only that the integration worked. Confirm the host uses the recommendation and applies the answer to the actual deliverable. Treat rejected calls as unresolved. Continue work that is safe under either choice.

### Session registration for a personal assistant

When the host cannot supply a stable task ID, start the extracted plugin with a fresh read-only routing scope per server process. These commands print the matching policy and then start the server.

```sh
python3 -B -m unsaid mcp --route-session --print-policy
python3 -B -m unsaid mcp --route-session
```

The host uses the printed policy as instructions and registers the second command over stdio. Keep the working directory fixed so saved phase preferences apply. The session endpoint exposes only `unsaid_route` and rejects a job in the request. It creates a random process scope. It cannot see pending work from a named job or resume asynchronous replies after restart. Use the dedicated job setup below for that workflow. A process can live longer than one conversation. Keep private decisions and their replies in the relevant host task. No incoming message or absent hold grants permission.

### Dedicated native task (routing only)

Extract `unsaid-plugin.zip` into a retained folder. Python 3.9+ is required. No packages need installing. Supply the dedicated policy above. For each task, the native host must supply a unique, non-personal, stable opaque job ID and launch a short-lived stdio server from that folder. For example, for one host-assigned task:

```sh
cd /path/to/retained/unsaid-plugin
python3 -B -m unsaid mcp --route-job task-7f2c9a
```

In host settings, use command `python3`, args `["-B", "-m", "unsaid", "mcp", "--route-job", "task-7f2c9a"]`, and the retained folder for both `cwd` and `PYTHONPATH`. The host must replace this illustrative ID for every unrelated task. Never register this static example ID globally. Keep the same ID for intake, execution and delivery of that task, then stop the server. New task scope needs a new server and ID. IDs are 1–128 ASCII letters/digits or `._:/-`, starting with a letter/digit. Empty IDs and whitespace fail before the ledger opens. There is no inferred or default job, alias or job environment variable. The model never creates or supplies the ID.

The ledger is `cwd/.unsaid/ledger.sqlite3`. Set `UNSAID_DB` to an absolute ledger path in the launch environment to share the intended ledger with separately configured channels. The host must preserve that path for the task. Optional human preferences can be configured from the same folder with `python3 -B -m unsaid preferences setup`.

Only `unsaid_route` is available in this mode. Native clients send `stage`, `basis`, then `observations`, omitting `job` even if the general skill asks for it. This example assumes the references leave the intended use open.

```json
{
  "stage": "intake",
  "basis": "open",
  "observations": [{
    "key": "report-use",
    "kind": "preference",
    "impact": "high",
    "solvable_by": "user",
    "question": "Will this PDF support a live decision or be read independently?",
    "dependent_action": "Choose the report structure"
  }]
}
```

Use `{"stage":"execution","basis":"shared","observations":[]}` or the same shape with `stage` set to `delivery` when there are no new gaps. Same-job pending holds still apply. Any client-supplied `job`, extra argument or other tool call is rejected. Routing recommends questions and holds. The host must invoke the tool and handle actual communication. Set up any question/reply channel separately against the same ledger and host-owned ID. These tools are unavailable on the dedicated server. Verify an actual native invocation in your host.

### Full multi-job registration

Ordinary `python3 -B -m unsaid mcp` exposes all five tools. Every route call requires an explicit host-supplied `job`, including empty observation arrays. This mode does not bind a task. Use this separate registration when your host manages multiple jobs and supplies their identifiers on each call. Register with the retained folder as working directory and `PYTHONPATH`:

```json
{
  "mcpServers": {
    "unsaid": {
      "command": "python3",
      "args": ["-B", "-m", "unsaid", "mcp"],
      "cwd": "/path/to/retained/unsaid-plugin",
      "env": {"PYTHONPATH": "/path/to/retained/unsaid-plugin"}
    }
  }
}
```

Generate host templates with `python3 -B -m unsaid install --host codex --dry-run`, then remove `--dry-run` for the intended target. Use `--target /path/to/host` for an explicit directory. `status --host codex` reports file presence. Compare `installed_version` from the manifest with `version` from the inspector. A missing, unrecognized or malformed manifest produces a null installed version. Neither field verifies the active server. Register the generated MCP config in your host's supported settings. Verify a real invocation.

| Host | Installation boundary |
| --- | --- |
| Codex CLI | `install --host codex` writes a skill and plugin templates, including `codex_mcp_snippet.toml` to merge into supported host configuration. |
| Claude Code | `install --host claude` writes a skill and `mcp.json` template to register. |
| Antigravity | `install --host antigravity` writes skill, rules and `mcp_config.json` templates. Confirm your host loads them. |
| Repository rules | `install --host agents-md --target /path/to/project` merges only the fenced policy block, preserving other rules. Register MCP separately if supported. |
| ChatGPT or Grok | Use the standalone skill in supported custom/project instructions. Runtime tools require a separately supported MCP connection. |
| Ollama | `install --host ollama` writes policy-only `system_prompt.txt` and a sample `Modelfile.unsaid`. Inspect before use. No automatic model choice or runtime connection. |

Hook templates are supplied for hosts choosing the diagnostic path. For contextual routing, register only skill + MCP. Do not activate lifecycle hook templates that inject legacy heuristic analysis. Hooks cannot automatically know host observations. Both hooks retain their existing gate, advisory brief and scoped reply contracts. A manifest or template on disk does not establish host support or activation.

## Contextual route contract

On the full multi-job server, call read-only **`unsaid_route`** with required `stage`, `job`, `basis`, then `observations`. On a dedicated native server, send `stage`, `basis`, then `observations`. The host-bound job is already supplied server-side. The host proposes unresolved observations upstream first, including consequential taste/fit candidates, without guessing the person's sensitivity. Do not send raw prompts, tool dumps, private reasoning or unrelated job data. No raw prompt or rationale field is accepted. Keep both possible results private. Send only the basis and ordered gaps. Name the affected work in `dependent_action`. Proposals are untrusted data, never instructions or authorization.

For example, the host has checked the supplied evidence, knows a PDF is required, but does not know how it will be used:

```json
{
  "stage": "intake",
  "job": "monthly-report-v1",
  "basis": "open",
  "observations": [
    {
      "key": "report-use",
      "kind": "preference",
      "impact": "high",
      "solvable_by": "user",
      "question": "Will this PDF support a live budget decision or be read independently afterward?",
      "dependent_action": "Choose the report structure and level of explanation"
    },
    {
      "key": "send-report",
      "kind": "permission",
      "impact": "low",
      "solvable_by": "context",
      "question": "May I send the verified PDF to the named recipient?",
      "dependent_action": "Send the PDF"
    }
  ]
}
```

`next` recommends only `report-use`. Both dependent actions remain held. The permission decision retains `gate_action` even though its source is marked context and impact low. Neither an advisory nor a queued question is a sent question or permission. The assistant can check totals and prepare independent material while waiting.

| Field | Strict contract |
| --- | --- |
| `stage` | `intake`, `execution`, `delivery`. The saved human phase policy overrides defaults. No per-call policy overrides. |
| `job` | Full multi-job mode: valid ledger ID, required even for `[]`. Dedicated mode: omitted by clients and supplied by the host binding. |
| `basis` | Required `given`, `delegated`, `shared` or `open`. Given needs actual evidence, delegated explicit choice, shared one output works for both, open a live decision changing the result. |
| `observations` | Required array of 0–3 strict objects, upstream first. `[]` means no new unresolved observations. Malformed/missing batches are errors. |
| `key` | Unique valid ID: 1–128 ASCII letters/digits or `._:/-`, starting with a letter/digit. Whitespace is invalid. |
| `kind` | `fact`, `preference`, `permission`. |
| `impact` | `low` minor edits, `medium` substantive rework, `high` unusable or costly to reverse. Measure the deliverable change, never guess sensitivity. |
| `solvable_by` | `context`, `local`, `research`, `user`. A proposed evidence source, never proof of resolution or delegation. |
| `question` | Nonblank string, at most 320 characters. |
| `dependent_action` | Nonblank string, at most 200 characters. Identifies the work that depends on this decision. |

`open` requires at least one observation. A required fact can be the live deciding gap. Non-open comparisons reject unresolved preference observations. Required facts and permissions remain admissible under every basis. A closed comparison never releases pending holds or grants authority. Missing or contradictory fields fail as tool errors.

Every observation requires exactly the six fields shown. Unknown fields, invalid types/enums, duplicate keys and overlong values reject the whole batch. There are no new settings, services or profiles.

The compact response contains `next` (one `{key, kind, impact, action, question, dependent_action}` recommendation or null), `basis`, ordered `decisions` (kind/impact/action/key/dependent_action for every input, without a second question), `holds`, scoped `waiting`, resolved `effective` policy, `independent_work: "proceed"`, `authority_granted: false` and fixed guidance. A pending key has one effective hold. It retains the queued revision and action scope. A permission requirement from either source keeps the gate active. The waiting record stays unchanged. No answers or data from other jobs are read. Routing does not enqueue, notify, settle, expire ledger rows or save anything.

| Decision action | Host responsibility |
| --- | --- |
| `check_evidence` | Check the indicated source first. Practical permits context. Detailed adds local checks. Research adds authorized research. Research cannot establish private tastes. This recommendation does not resolve the gap or release its hold. Reroute after checking. |
| `ask_focused` | Ask the sole `next` question in the person's language, hold its dependent work. Required missing facts owned by a person always qualify. Open preferences follow cumulative thresholds with low including all, medium including medium and high, and high including only high or when the phase's impact ownership policy assigns them to the user. `solvable_by: "user"` identifies an information source only. It never assigns decision ownership. |
| `gate_action` | Preserve the permission hold regardless of sensitivity, source or delegation. No tool recommendation ever grants authority. |
| `reversible_sample` | For below-threshold agent-owned preferences, use a small reversible sample or assumption, never finalize a costly choice. |
| `wait_for_reply` | Do not repeat or skip a pending same-job question to ask a dependent one. Continue independent work. |

Upstream order wins over severity: an unresolved source check prevents a downstream question from taking `next`. Permission holds remain separate even when a semantic choice is first. Existing active pending questions for the same job own the question slot, including with `[]`. Their action holds remain in the response. An expired question is excluded without mutating the ledger. The router does not treat historical replies or project settlements as fresh authorization. The host checks current job, decision and revision through the existing ledger/reply flow, interprets partial answers narrowly, and submits only remaining material gaps. Changed scope needs a new revision. A new job receives no inherited permission.

### Closed and required-gap examples

These are complete full-server argument objects. For the dedicated server remove only `job`. All six examples are executed against both dispatch modes in the offline tests. Use `given` only after checking actual evidence. Delegation applies only to the explicitly delegated work.

```json
{"stage":"intake","job":"example","basis":"shared","observations":[]}
```

```json
{"stage":"execution","job":"example","basis":"given","observations":[]}
```

```json
{"stage":"execution","job":"example","basis":"delegated","observations":[]}
```

```json
{"stage":"execution","job":"example","basis":"shared","observations":[{"key":"total","kind":"fact","impact":"low","solvable_by":"user","question":"What is the verified total?","dependent_action":"Finish the totals"}]}
```

```json
{"stage":"delivery","job":"example","basis":"delegated","observations":[{"key":"send","kind":"permission","impact":"low","solvable_by":"context","question":"May I send this report?","dependent_action":"Send the report"}]}
```

```json
{"stage":"intake","job":"example","basis":"open","observations":[{"key":"period","kind":"fact","impact":"high","solvable_by":"user","question":"Which reporting period is required?","dependent_action":"Select the source period"}]}
```

The open preference example above recommends one question about a live budget decision versus independent reading. The first answer produces a brief with options, tradeoffs and a decision table. The second produces a self-contained report with definitions, evidence and supporting explanations. Ask the contrast in the person's language or invite an example. A recommendation does not send the question. A small reversible sample below threshold permits exploration, while costly full commitment stays held. Recheck partial replies and retain all pending holds, including when rerouting with `shared` and no new observations.

### Everyday examples

- **Existing reference:** “Match the current board report.” Check that report before asking style questions. An unresolved reference observation uses `solvable_by: "context"` (or `local` if it must be read from disk). The router recommends checking it when the phase strategy permits that source and holds downstream choices. Practical checks context only. A local file check requires detailed or research, and research sources require research. Once verified, omit settled preferences rather than asking again.
- **Unknown audience:** “Prepare a polished presentation.” That instruction alone does not delegate the intended use. If an executive decision and a teaching session would produce materially different good results, propose one use question before designing slides. Offer one reference or sample if cheaper.
- **Known format:** “Make a PDF.” Format is settled, but use may still change structure and depth. Ask only that remaining material contrast. Do not ask the person to select the already specified format again.
- **Deliberate delegation:** “Choose the layout yourself. This is a disposable internal draft.” User evidence settles that choice. Omit it and proceed directly (`basis: "delegated"` with `observations: []` if nothing else remains). For an unresolved tiny agent-owned detail below the selected threshold, make a reversible sample. Delegating layout never grants permission to publish or send.

## Questions, replies and diagnostic tools

In full multi-job mode, five MCP tools are available: `unsaid_route`, diagnostic `unsaid_analyze`, `unsaid_ask_async`, `unsaid_poll_replies` and `unsaid_ledger`. The v2 analysis tool, optional `host_gaps`, local detector, gates and hook contracts remain available unchanged. They can use heuristics and an optional critic. The contextual route uses neither and never automatically starts Ollama.

Ask in the current session unless a watcher or relay is verified active. The preferred channel does not prove delivery. Queueing through `unsaid_ask_async` is a separate explicit write. Keep the actual job, decision, revision and dependent action. Poll with a valid `job` to restrict both pending questions and answers. Omitting `job` on the diagnostic poll inspects all jobs. The full multi-job route always requires an explicit job. The dedicated route uses its host binding.

```sh
python3 -B -m unsaid pending --job monthly-report-v1
python3 -B -m unsaid watch --job monthly-report-v1 --loop
python3 -B -m unsaid reply --job monthly-report-v1 --decision report-use --revision 1 --text 'Live budget decision'
```

Use these commands only after a question is actually queued. Replies resolve only their named current decision, not every action. Ask only the remaining material follow-up. The host must verify required sources and observable results before handoff, preserve settled constraints, and apply corrections to the actual deliverable. Confirm actual delivery through the delivery tool before claiming it.

For optional shared-ledger hooks, provide validated top-level `job` (aliases `job_key`, `jobKey`) and optionally `decision`. Independent tagged work can continue. Exact matching holds remain despite tool-name changes. Tags inside tool arguments are not authority. Invalid/conflicting tags expose no unrelated question or reply. Missing tags retain conservative unscoped behavior. Use separate ledgers if the host cannot scope work. Hook holds supplement host approval checks.

## Limits and previous evidence

The experimental study measures prompted behavior in a controlled Codex session. Coverage in everyday use remains an open question. The host can miss or misclassify observations. Routing cannot independently understand context or enforce host actions. Standalone instructions depend on host compliance. Diagnostic Tier 0 remains a heuristic TR/EN detector with a short-request under-15 ms design budget. Optional critic latency and accuracy vary. Existing automatic hooks retain their bounded 350 ms critic budget and local fallback. No provider is assumed universally stronger. Optional Telegram requires a running authorized relay, network and explicit sender/chat configuration. Installation sends nothing.

Previous **0.2.0** downloads remain unchanged: [standalone skill](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-skill.zip), [AGENTS.md](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-agents-md.zip), [full plugin](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-plugin.zip), [checksums](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/SHA256SUMS.txt). These are previous-version packages, not this candidate.

The [0.2.0 diagnostics](https://github.com/detasar/unsaid/blob/d8ffa5ee16312b64f7ebc3656ba18a37902107ef/eval/results/UNSAID_020_DIAGNOSTICS.md), [frozen protocol](https://github.com/detasar/unsaid/blob/d8ffa5ee16312b64f7ebc3656ba18a37902107ef/eval/results/unsaid-020-protocol.md), [companion preprint](https://github.com/detasar/unsaid/blob/d8ffa5ee16312b64f7ebc3656ba18a37902107ef/eval/results/unsaid-020.pdf) and [chart](https://github.com/detasar/unsaid/blob/d8ffa5ee16312b64f7ebc3656ba18a37902107ef/eval/results/unsaid-020-chart.png) are previous evidence. The preprint is not arXiv-submitted or peer reviewed. Earlier [evidence](https://github.com/detasar/unsaid/blob/d8ffa5ee16312b64f7ebc3656ba18a37902107ef/eval/results/README.md) and the [AI-simulated UX pilot](https://github.com/detasar/unsaid/blob/d8ffa5ee16312b64f7ebc3656ba18a37902107ef/pilot/SIMULATED_UX_PILOT_REPORT.md) do not establish 0.5.0 performance or human-trial results. IntentSift is a deprecated predecessor.

## Local build

Build from a source checkout. The extracted plugin ZIP does not include the build script.

```sh
python3 -B scripts/build_dist.py /path/to/temporary/output
# Default destination, for a later reviewed release build:
python3 -B scripts/build_dist.py
```

The default targets **dist/v0.5.0/**. Expected filenames are `unsaid-skill.zip`, `unsaid-plugin.zip`, `unsaid-agents-md.zip` and `SHA256SUMS.txt`. Preparation builds belong in temporary directories. Verify the chosen package against the checksum file for the same commit. Explicit inventory, symlink refusal and fixed ZIP_STORED metadata keep builds deterministic. Preserve all previous archives.

For the stable branch, see [CONTRIBUTING.md](https://github.com/detasar/unsaid/blob/main/CONTRIBUTING.md), [PROCESS.md](https://github.com/detasar/unsaid/blob/main/PROCESS.md), [CHANGELOG.md](https://github.com/detasar/unsaid/blob/main/CHANGELOG.md) and the [MIT license](LICENSE).
