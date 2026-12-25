# audit-links

**A public, checkable list that connects security audits to the exact Stellar contract code they covered.**

[![CI](https://github.com/auditmatch/audit-links/actions/workflows/ci.yml/badge.svg)](https://github.com/auditmatch/audit-links/actions/workflows/ci.yml) [![Malware check](https://github.com/auditmatch/audit-links/actions/workflows/malware.yml/badge.svg)](https://github.com/auditmatch/audit-links/actions/workflows/malware.yml) ![Status](https://img.shields.io/badge/status-early%20version-yellow.svg) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

> **Status:** five real records, all for Soroswap contracts on mainnet. For all five the audited code is still **unknown**, because neither report gives a code hash. Finding it is the main work here. The main project is [auditmatch/auditmatch](https://github.com/auditmatch/auditmatch).

## Why this exists

[auditmatch](https://github.com/auditmatch/auditmatch) compares the code that was audited with the code running now. For that it must know which contract and which code version each audit covered.

That information is rarely written down in one place. On 24 December 2026 the [Stellar Security Portal](https://stellarsecurityportal.com) returned 88 audit records to us, and none had a contract address or code fingerprint. This repository holds the missing link, with a source for every claim.

## What a record looks like

One small file for each contract and audit. An example with invented values:

```json
{
  "project": "Example Lending",
  "auditor": "Example Security",
  "report_url": "https://example.org/audit.pdf",
  "report_date": "2026-05-01",
  "network": "mainnet",
  "contract_id": "C...",
  "audited_wasm_hash": "9f2c...",
  "evidence": "Page 3 of the report lists this hash",
  "confidence": "stated in report"
}
```

| Confidence | Meaning |
|---|---|
| stated in report | The report itself gives the hash |
| confirmed by team | The project or auditor confirmed it in public, with a link |
| rebuilt from source | Somebody rebuilt the audited source and got this hash; the steps are included |

If none of these is possible, the hash stays empty and the result is "unknown". We do not guess.

## How it fits together

```mermaid
flowchart LR
    A[Audit report] --> B[Contributor writes a record]
    B --> C[Automatic format check]
    C --> D[Second person checks the evidence]
    D --> E[audit-links]
    E --> F[auditmatch]
```

## Decisions and why

- **Data lives apart from code.** People who cannot program can still help, and other tools can use the list without using ours.
- **Two people see every record.** One wrong record could tell users that changed code is the audited code.
- **One file for each contract and audit.** Two contributors rarely edit the same file, so there are fewer conflicts.

## The records we have

| Contracts | Auditor | The report covers | Hash in the report |
|---|---|---|---|
| Soroswap factory and router | OtterSec, February 2024 | `soroswap/core` at commit `d891832` | none |
| Soroswap aggregator and its adapters for Soroswap and Phoenix | Runtime Verification, August 2024 | `soroswap/aggregator` at two named commits | none |

"Unknown" says nothing bad about Soroswap. Both reports name the exact source code, which is more than many do. What is missing is the step from source code to the compiled code that runs.

Soroswap also publishes the hashes of the code it deployed. We do not enter those as audited hashes. They show what was deployed, not what was reviewed.

**What we could prove:** the Soroswap factory and router that run on mainnet are exactly the public source code at commit [`42483fc`](https://github.com/soroswap/core/tree/42483fc4c1fc65d1a64b4b460383a3d937cf45e7). We compiled it again and got the same hashes. [`rebuilds/`](rebuilds) shows how to repeat it.

## Use the records

With [Go](https://go.dev/dl/) 1.25 or newer, from a folder that holds both repositories:

```bash
git clone https://github.com/auditmatch/audit-links
git clone https://github.com/auditmatch/auditmatch
cd auditmatch
go run ./cmd/auditmatch check ../audit-links/records/mainnet/*.json
```

GitHub does the same every Monday and on every change to `main`.

## Project structure

```text
records/mainnet/    one JSON file for each contract and audit
examples/           a good record and one with four mistakes
rebuilds/           recipes that compile public source again, and their results
tools/rebuild.py    follows a recipe and compares the hashes
tools/check.py      checks names and duplicates, and asks auditmatch to check the rest
```

You do not need to program to add a record.

## Tests

```bash
python3 tools/test_check.py
python3 tools/test_rebuild.py
python3 tools/check.py /tmp/auditmatch
```

The last command needs the main tool; [CONTRIBUTING.md](CONTRIBUTING.md#set-up) shows how to build it. On `main`, GitHub also reads the code that each contract runs now.

## Roadmap

| Stage | Work |
|---|---|
| 1 (done) | The format, the automatic check and five records |
| 2 (now) | [Rebuild](rebuilds) the source and find the audited hash for these five |
| 3 | Work through public audit reports |
| 4 | Ask auditors to publish the hash in new reports |

## Similar work

The [Stellar Security Portal](https://stellarsecurityportal.com) has the largest collection of Stellar audit reports. [A proposal there](https://github.com/Inferara/soroban-security-portal/issues/291) would let a report store the hashes it covered. We do not want two lists that disagree. What this repository adds is the contract address and the evidence for each hash, and we would like to offer every proven hash to the Portal.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. In short: pick an open issue, say you are taking it, keep the pull request to that one issue, and include a test.

We plan to apply to the [Stellar Wave on Drips](https://www.drips.network/wave/stellar), where contributors earn points for finished issues. **This repository is not listed there yet.** Until it is, contributions are welcome but earn no Drips points.

## Security

Please do not open a public issue about a security problem. [SECURITY.md](SECURITY.md) explains what to do.

## Related projects

This is one of six open-source projects that help people check whether the Stellar software they depend on is safe. Each one works alone.

| Project | Problem it looks at |
|---|---|
| [impostorwatch](https://github.com/impostorwatch/impostorwatch) | Fake packages that imitate official ones |
| [domainwarden](https://github.com/domainwarden/domainwarden) | Project websites taken over by attackers |
| [forkready](https://github.com/forkready/forkready) | Apps that break when the network upgrades |
| [ledgersentry](https://github.com/ledgersentry/ledgersentry) | Ledger data that no longer adds up |
| [contractcontact](https://github.com/contractcontact/contractcontact) | Contracts with no way to reach their owner |

## License

[Apache License 2.0](LICENSE)
