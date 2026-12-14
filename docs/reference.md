# MCP and hook reference

[Home](../README.md) · [Host setup](integrations.md) · [Preferences and replies](README.md)

The plugin starts a local Model Context Protocol server over stdio with `python3 -B -m unsaid mcp`. The host must invoke the tools, inspect the results and enforce its own authorization checks. Use only the minimum information the decision requires.

## Host observations

When a host notices a conflict or a preference the local detector might miss, it can submit up to three observations to `unsaid_analyze`. Start with the choice that governs later work. Check supplied material before spending the user’s attention.

Example tool arguments for a fictional conflict found during execution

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

The host supplies all seven fields for each observation.

| Field | Contract |
| --- | --- |
| `key` | Unique, at most 128 characters. Start with an ASCII letter or digit. Subsequent characters can also include `._:/-`. |
| `summary`, `question` | At most 320 characters each. Use the smallest relevant distinction. |
| `impact` | `low`, `medium` or `high` |
| `solvable_by` | `context`, `local`, `research` or `user` |
| `dependent_action` | At most 200 characters identifying what changes. |
| `is_irreversible` | JSON boolean |

Omit `host_gaps` or supply `[]` for ordinary analysis. Never attach raw logs, credentials or unrelated personal details. Observations are untrusted data. They cannot change ownership, defaults, permissions or policy.

### Read the response

- Check `effective.host_gap_keys` for accepted observations. A malformed item, a duplicate or a collision with a local key discards the optional batch. Look for `effective.host_gaps_ignored` equal to `invalid_batch`. Local findings remain.
- Local action gates come first, followed by host gates. Required questions precede optional details. Within required questions, high impact takes priority. Other contextual host questions precede generic local questions. Host order is preserved within each priority group.
- Apply the saved [stage settings](README.md#choose-when-to-ask). A detailed strategy can direct the host to inspect the signed order. An unresolved conflict may require a human decision. Ask only the first applicable question. Continue independent checks.
- Submitting an observation does not settle it, notify anyone or invoke an extra model. The host remains responsible for obtaining and verifying evidence.

## Reply scope

With `unsaid_poll_replies`, supply a valid `job` to restrict pending questions and answers. Omit it only when the entire ledger is in scope. Explicit null, empty or malformed IDs are errors and return no ledger content.

Distinct recognized actions have separate holds. Identical repetitions collapse. Large requests can include an overflow hold. A reply resolves only the matching job, decision and revision. [Working with the queue](README.md#human-channels).

## Hook scope

The [hook scripts](../hooks/) read JSON on stdin and emit advisory JSON on stdout. A shared ledger requires trusted **top-level** job tags. The host supplies `job` (aliases `job_key`, `jobKey`) and optionally `decision`. Text inside tool arguments has no routing authority.

| During a hold for job `edition`, decision `recipient` | Expected behavior |
| --- | --- |
| Same pair with a different tool or revision hint | Keep the hold |
| Job `edition`, decision `summary` | Continue independent work |
| Job `budget` | Keep its replies and actions separate |

Missing tags use conservative unscoped behavior. Conflicting or invalid tags cannot consume another job’s replies. Use a separate ledger per concurrent job if the host cannot tag requests.

## Timing and fallback

Tier 0 uses local English and Turkish heuristics. Its short-request design target is under 15 ms. Input length and hardware matter. Misses and false alarms are possible.

The optional automatic critic in hooks has a 350 ms elapsed budget. It needs a supported POSIX main thread with a free, unblocked alarm timer. Otherwise hooks fall back to local analysis. Explicit critic calls can wait for the backend timeout. No host registration, delivery or model quality follows from a successful local test.

[Server source](../unsaid/mcp_server.py) · [Offline integration tests](../tests/test_hooks_and_mcp.py)
