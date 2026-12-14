# Python runtime

[Quickstart](../docs/README.md) · [MCP contract](../docs/reference.md) · [Tests](../tests/README.md)

The runtime turns a request and optional host observations into decisions. The host chooses which work to perform and verifies the outcome. Start at [cli.py](cli.py) for the command line or [mcp_server.py](mcp_server.py) for stdio tools.

| Step | Implementation |
| --- | --- |
| Describe a decision and apply the active stage | [models.py](models.py), [preferences.py](preferences.py) |
| Locate recognized actions, contradictions or corrections | [detector.py](detector.py) |
| Rank possible questions under the saved policy | [voi.py](voi.py) |
| Format the advisory text for a host | [brief.py](brief.py) |
| Track work, scope replies and deliver notifications | [ledger.py](ledger.py), [channels.py](channels.py) |
| Write host files and inspect installation status | [installer.py](installer.py) |
| Record and summarize opt-in pilot feedback | [pilot.py](pilot.py) |

## Two invariants

**Preserve local findings.** A host may submit up to three contextual observations. Invalid batches leave the local analysis intact. A suggestion from the detector or host cannot authorize an action.

**Keep replies in scope.** A question is identified by job, decision and revision. Replay requires the same normalized question, ordered options, recommendation, dependent action and gate flag. A changed contract needs a new revision. Only a new enqueue can trigger an MCP notification.
