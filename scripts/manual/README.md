# Frozen plugin documentation

These six files are the exact manuals distributed with [the 0.2.0 plugin](../../dist/v0.2.0/). Keep the original branch names, links and dates intact here. Use the [current user guide](../../docs/README.md) for setup.

| Build input | Location in the plugin |
| --- | --- |
| [plugin.md](plugin.md) | `README.md` |
| [hooks.md](hooks.md) | `hooks/README.md` |
| [integrations.md](integrations.md) | `integrations/README.md` |
| [plugins.md](plugins.md) | `plugins/README.md` |
| [skills.md](skills.md) | `skills/README.md` |
| [unsaid.md](unsaid.md) | `unsaid/README.md` |

The [builder](../build_dist.py) reads this fixed inventory. The [release test](../../tests/test_release_contract.py) compares the resulting manuals with the published ZIP. Changes to the website can therefore ship without changing the release.
