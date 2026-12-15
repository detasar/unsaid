<p align="center">
  <img src="docs/unsaid.svg" alt="Unsaid" width="224">
</p>

<p align="center">
  <strong>Catch the detail that changes the work.</strong>
</p>

<p align="center">
  <a href="#choose-a-download">Get started</a> &nbsp;·&nbsp;
  <a href="docs/examples.md">Examples</a> &nbsp;·&nbsp;
  <a href="research/README.md">Research</a>
</p>

<p align="center">
<picture>
  <source media="(max-width: 680px)" srcset="docs/board-mobile.svg">
  <img width="100%" src="docs/board.svg" alt="You ask for board slides. The assistant asks what the board will decide. You say which site to open next. The opening slide compares two sites by capacity and opening date.">
</picture>
</p>

Unsaid helps AI assistants spot missing details that could change your work. It guides them to check the evidence first, ask only when your answer matters, and keep the rest moving.

## Choose a download

**[Get the skill ↓](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-skill.zip)**  
Unzip it and copy the `unsaid` folder into your assistant’s skills directory. Or paste the [instructions](skills/unsaid/SKILL.md) into a project.

**[Add to AGENTS.md ↓](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-agents-md.zip)**  
Merge the marked block with your repository’s existing rules.

**[Download the plugin ↓](https://raw.githubusercontent.com/detasar/unsaid/main/dist/v0.2.0/unsaid-plugin.zip)**  
Save preferences for each stage, track pending decisions and connect local MCP tools. Requires Python 3.9+ on POSIX.

[Setup by host](docs/integrations.md) · [Preferences](docs/README.md#choose-when-to-ask) · [Checksums](dist/v0.2.0/SHA256SUMS.txt)

<a id="start-locally"></a>
<a id="connect-your-host"></a>
<a id="human-channels"></a>

## Try it

Ask your assistant to draft a report and send it to a client. If the recipient is unclear, it should prepare the draft and ask who should receive it. When you supply the name, it should keep the work it already did.

[Run the offline demo](docs/README.md#run-the-local-plugin) · [See how replies work](docs/README.md#human-channels)

<a id="limits-and-evidence"></a>

## How well does it work?

**0.2.0 is experimental.** The example above illustrates the intended behavior. The skill depends on the host. The local detector can miss preferences. Your host controls permissions and delivery.

[Release results](eval/results/UNSAID_020_DIAGNOSTICS.md) · [Experiments](research/README.md) · [Limitations](docs/reference.md#timing-and-fallback)

<a id="development"></a>

---

[Contribute](CONTRIBUTING.md) · [Project map](CONTRIBUTING.md#repository-map) · [Changelog](CHANGELOG.md) · [MIT](LICENSE)
