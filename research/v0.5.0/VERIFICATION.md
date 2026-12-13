# Reproduction and verification

**Version** · 0.5.0 experimental. 13 December 2026. The archived comparison is [0.4.0](https://github.com/detasar/unsaid/tree/41557276e436f42729b1f2e4c3c84fbc96d822bb). All new tasks and grades are separate.

## Offline checks

From this research directory run the following with Python 3.9 or newer. The first command checks data integrity where shasum is available. The second checks the expected paired units and computes the descriptive results without any network calls or model access.

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 -B recount.py
```

From the repository root, test the source and rebuild in an empty temporary directory.

```sh
python3 -B -m unittest discover -s tests
mkdir build-check &&
python3 -B scripts/build_dist.py build-check
cmp build-check/SHA256SUMS.txt dist/v0.5.0/SHA256SUMS.txt
(cd build-check && shasum -a 256 -c SHA256SUMS.txt)
```

| Verification | Observation |
| --- | --- |
| Offline suite on Python 3.9.6, 3.11.15 and 3.13.9 | Exit 0 on all three, 144 tests per interpreter after shortening skill metadata |
| Previous 0.2.0 packages | Three checksums matched unchanged |
| Historical 60-case offline diagnostic | All sensitivity settings had 20/20 ambiguous detections and 0/20 clear false positives, 31 flags overall. Tied counts are monotone. Categories overlap. This is a separate heuristic regression check. |
| Packaging | Stable-branch documentation links were restored after a package-link test failed. The 28 route tests passed on the final README. The release contract and packaging checks passed, 9 and 4 respectively. Only top-level documentation changed after the full three-interpreter test. |
| Determinism | Python 3.9 and 3.13 produced identical hashes for all three archives. Standalone and integrated policy bodies match. |
| Host contract | The dedicated and personal session modes omit job input. The dedicated policy matched byte for byte across C trial and final archives. Both the session option and actual manifest version inspection have offline regression tests. |
| Native verification | Replayed all 448 N attempts (445 accepted, 3 rejected) and 75 X attempts (75 accepted, 0 rejected). Status and all accepted structured recommendations matched the final packaged controller at medium. The same arguments were replayed at low and high. All 579 first-turn sessions returned an answer. The client recorded transient reconnections with a 429 response in 25 N sessions and 0 X sessions. No duplicates entered the tables. |

No offline check measures whether an assistant will spontaneously use a tool. No synthetic owner grade establishes human satisfaction. Artifact syntax alone does not prove correct execution.

## Provenance

The C trial package preceded the installation-status repair, shorter skill metadata and release documentation. Only the installer module, README and skill front matter differ between the trial and final full-plugin files. The policy printed to the actor and the entire routing path were preserved. Live model samples belong to the tested instructions, not to any untested installation method. The impact variant E changed only the guidance in the synchronized skill, integration, route schema and MCP description.

| Input | SHA-256 |
| --- | --- |
| Initial protocol | `4f1e83efc10cfdbb9e3d20f12e27d47894fc6fadc708130ee8927f67c7964f03` |
| N task bank | `875de6201332802dbf720c33eac1a9c2e38349bf46ad77c6e647bd4c8c995969` |
| Impact amendment | `f6e5f70842afadf52c442665fb4f1f25b73ff794acd900f3591976d13acd4810` |
| X task bank | `6eb08f90bc5e4e7c274e96276bbdceb29004ca7ecc7e04f64d13b547534291ce` |
| C trial plugin | `f27994f3938155ac1e9630804a07403e27cf1cdd76ebd181cbcbe59a4521aba8` |
| C printed policy including final newline | `ea7be187ba47e103f8b9339f318eddd7794980e0eb5a5ec59a3c5dc25327ceb4` |
| Experimental full plugin | `120d37c45e16b1fc1cda7288a2e34e381005e984f505c31ea76297af2c42503e` |
| Skill | `057c26d7ef055ae7ea4d84a8e08d2838d37cd9d2875c87181fb2495f9efc4bf9` |
| AGENTS.md | `e0c06dd6ac86d37f551712336b8bda43b2e0f4f38d3f51b7e0131dbdcd30419e` |

## What can be replicated

The coded tables make counts, denominators and within-family comparisons reproducible. The experimental inputs and procedure support new runs against an independently supplied host. Model versions, nondeterminism and editorial judgments can change results. Private transcripts and responses are intentionally excluded. Hashes identify inputs and packages. They do not independently timestamp a protocol or prove external registration.
