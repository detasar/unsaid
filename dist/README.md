# Downloads

Use [v0.2.0](v0.2.0/) for the current experimental release. The unversioned ZIPs beside this page are preserved 0.1.0-era archives. Always use the checksum file from the same directory as the downloaded package.

| Package | Guide |
| --- | --- |
| [Skill](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-skill.zip) | [Install the instructions](../docs/README.md#try-it-in-a-conversation) |
| [Repository rules](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-agents-md.zip) | [Merge into AGENTS.md](../docs/integrations.md#repository-rules) |
| [Plugin](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-plugin.zip) | [Run offline](../docs/README.md#run-the-local-plugin) |

From the repository root, verify all three checked-in archives.

```sh
(cd dist/v0.2.0 && shasum -a 256 -c SHA256SUMS.txt)
```

[Checksums](v0.2.0/SHA256SUMS.txt) · [Reproducible build](../scripts/README.md) · [Research candidates](../research/README.md)
