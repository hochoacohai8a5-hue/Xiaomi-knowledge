# Contributing to Xiaomi Knowledge

A good report identifies both the decision and the exact software that made it. The same codename can run different regional builds. The same firmware can also have an updated Launcher or retained settings.

## What to include

| Field | Example or instruction |
| --- | --- |
| Hardware | Retail model, device codename and relevant platform identifier |
| Software | Complete ROM string, region, Android API, package version name and code |
| Evidence type | Static binary, shipped configuration, runtime observation, external report or hypothesis |
| Source | Public URL or artifact name, SHA-256 and acquisition date |
| Location | Class, method, resource and line, or library plus ELF virtual address |
| State | Update and restore history, prior changes, enabled features and user profile type |
| Result | Input, branch taken or predicted, observed outcome and remaining unknowns |
| Reproduction | Read-only steps, tool versions and a counterexample when available |

## Before submitting

- Preserve existing catalog IDs when correcting a finding. Identify the affected builds. Update both language tables and the relevant documentation together.
- Separate a static default from a live value. Label a simulation as a simulation and a user's report as a report.
- Share only data you may publish. Prefer digests, locations and small derived tables. Leave firmware, APKs, device backups and full disassemblies out of submissions.
- Review logs manually. Remove serial numbers, IMEI, account identifiers, network names, personal paths, messages and unrelated app activity.
- Keep independent changes separate. Explain the previous conclusion and which new observation changes it.

After a deliberate data or report change, regenerate the data manifest on Linux and check the results from the repository root.

```sh
find data reports -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > data/SHA256SUMS
python3 tools/verify.py
python3 -m unittest discover -s tests
```
