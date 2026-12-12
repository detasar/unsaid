# Technical verification · 13 December 2026

The software checks below establish reproducibility of the package and behavior of tested paths. See [Results](RESULTS.md) for model and host observations. A test pass offers no guarantee of user satisfaction.

## Final experimental build

| Check | Outcome |
| --- | --- |
| Python 3.9.6 offline suite | 141 tests, exit 0 |
| Python 3.11.15 offline suite | 141 tests, exit 0 |
| Python 3.13.9 offline suite | 141 tests, exit 0 |
| Historical 60-case detector check, local rules only | Exit 0, 20/20 ambiguous and 0/20 false alerts at each setting, nested thresholds. The remaining groups overlap |
| Detector latency, 95th percentile, low / medium / high | 0.97 / 0.68 / 0.45 ms in that run. These figures exclude inference |
| Distribution comparison | Three ZIPs and checksum lists matched byte for byte across two builds |
| Previous 0.2.0 and 0.3.0 checksums | Three of three matched in each archive |
| Frozen compact skill vs extracted skill | Identical bytes |
| 478 scheduled submissions × 3 settings | 1,434 valid responses from the final package. All matched the prior compact build |
| 45 native sessions, 72 actual call attempts | Replayed 38 valid and 34 rejected calls on the final build. All accept/reject decisions and all valid payloads matched |
| Focused independent static review | An isolated GPT-6.3 Astra session found no remaining blocker for this experimental snapshot in the supplied excerpts |

The native sessions ran on two earlier builds in the same development series. The last review changed error handling of malformed request envelopes and pending holds, plus tests and documentation. No new model performance is attributed to replay. The scheduled synthetic jobs used separate empty ledgers. Focused offline tests cover pending states.

## Run the checks in a source checkout

```sh
python3 -B -m unittest discover -s tests
python3 -B eval/runner_ollama.py --mode detector --tier1 off
python3 -B scripts/build_dist.py
(cd dist/v0.4.0 && shasum -a 256 -c SHA256SUMS.txt)
python3 -B research/recount.py
```

For the standalone notes, use `python3 -B recount.py` in their directory. The code requires the Python standard library. It recounts coded observations. It does not contact a provider, generate fresh outputs or independently regrade unpublished answers.

## Integrity and changes after review

An intermediate 139-test run launched three interpreters concurrently. On 3.9 a pre-existing large-input detector timing check took 2.37 seconds against a two-second limit. The exact same build passed 139 tests on that interpreter when run separately. Contention is a plausible contributor. No timing limit was changed and no case was removed. Final runs were serial.

The first reviewer received two distinct configuration placeholders rendered with the same anonymized token, producing an apparent syntax issue in the excerpt. Checking the actual source and assigning distinct neutral tokens in the second review resolved it. No private values were included. The first review also found two real problems. Non-object request parameters were reported as a general parse error with a lost request ID. A key that was already pending could appear twice with conflicting holds. The final package preserves the request ID, returns an invalid-parameters error, and retains one effective hold per pending key. It preserves the pending scope and the stricter permission requirement. The stored waiting record stays unchanged. Both changes have regression tests.

The independent review covered selected source, policy, usage and test excerpts. The coordinator verified identity and ran the checks. The reviewer did not operate the host, repeat the experiment or certify a stable release.

## Build identifiers

SHA-256 identifies each file. The product snapshot includes all 113 tracked or newly added product files outside the research supplement. To compute its fingerprint, create a mapping of relative file names to SHA-256 hex digests, serialize with Python JSON using sorted keys and compact separators, and hash the resulting UTF-8 bytes. Exclude untracked builds and the research directory. The separate research checksum list covers the release tables and notes.

| Item | SHA-256 |
| --- | --- |
| Final product snapshot | `23df48b3472e136fc549d87bc9c38c4c4853b51b5bda32120f6eadee383a6522` |
| Frozen compact skill file | `2e70dee7eb2a3d78f1ffb6b61034006ee5063a085ee1da8dc067dd0b6f39e91d` |
| Earlier compact plugin, host development probes | `19690959c6e7ef7852a14f4130e4848657d35439001bf6f1b823104f3e3cc5c9` |
| Plugin with generated instructions, native transfer probes | `9738d5a95d1020e2a14d4a0e529b0ac1028c6e7815b34f0f64688dedabe40860` |
| Generated dedicated policy including terminal newline | `47ebd277ed513a0929fd944e9d5e26d952eb87272d60ce8585ba7ca6142f7ca3` |
| Final experimental plugin | `76e97f01f19f070cd89d0688a93c7d0dffd66b4e8fa3b6e7741cf7a7ce02fa3f` |
| Standalone skill | `70fcb91f4dc77815e76407432ebfe58803b899af4ad10429ee44cf7d36e03e06` |
| Portable AGENTS policy | `6c26d7923f70ae0181da12d8ec08e8bf0f4c69b7f8491444bd54fd76e821ddaa` |
