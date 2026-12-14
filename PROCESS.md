# How we develop Unsaid

[Contributing](CONTRIBUTING.md) · [Research record](research/README.md) · [Changelog](CHANGELOG.md) · [Previous process and milestones](research/process-2026-12-12.md)

## From a missed expectation to a product change

```mermaid
flowchart TD
    A["Describe an observable failure"] --> B["Identify the decision that changed the outcome"]
    B --> C["Freeze tasks, clear controls and success criteria"]
    C --> D["Compare against the same baseline"]
    D --> E{"Does the measure survive controls?"}
    E -->|No| F["Report the failure and revise the test"]
    F --> C
    E -->|Yes| G{"Does the delivered work improve at acceptable cost?"}
    G -->|Unclear| H["Keep the candidate in research"]
    G -->|Yes| I["Verify behavior, packages and host use"]
    I --> J["Review the exact candidate before release"]
```

The central question is whether the user can put the result to use. Record unnecessary interruptions and wrong changes alongside improvements. Keep model simulations, human ratings from other studies and direct observations of product use separate.

[Study 10](research/README.md) exposed a scoring problem. Generic repetitions received credit. A stricter test removed those false positives but also missed useful questions. Focus remains available for research while the public packages stay at experimental 0.2.0.

## Release checks

1. Preserve prior versions, measured inputs, protocols and historical findings. Label any exploratory follow-up separately. Use synthetic or authorized public material and remove private data from evidence.
2. Implement the smallest change that addresses the underlying mechanism. Preserve independent action scopes, required permissions, saved profiles and reply isolation.
3. Run the [offline checks](CONTRIBUTING.md#verify-your-change) on Python 3.9, 3.11 and 3.13. Record failures and limitations. Verify real host behavior separately for integrations.
4. Build [all three packages](scripts/README.md) into a temporary directory. Verify checksums, inspect the archive contents and run the extracted plugin. Keep each version together with its matching instructions, protocol and diagnostics.
5. Obtain independent review of the exact release candidate. Publish only reviewed, authorized release assets to their versioned location. Preserve prior downloads. Inspect the public bytes after publication.

The [earlier process record](research/process-2026-12-12.md) is preserved verbatim. Branch labels and measurements there belong to their original snapshots.
