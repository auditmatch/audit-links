# audit-links

**A public, checkable list that connects security audits to the exact Stellar contract code they covered.**

![Status](https://img.shields.io/badge/status-planned-lightgrey.svg) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

> **Status:** planned. There is no code or data here yet. Work starts when the main tool can compare one contract with one record. The main project is [auditmatch/auditmatch](https://github.com/auditmatch/auditmatch).

## Why this exists

[auditmatch](https://github.com/auditmatch/auditmatch) compares the code that was audited with the code running now. For that it must know which contract and which code version each audit covered.

That information is rarely written down in one place. On 24 December 2026 the [Stellar Security Portal](https://stellarsecurityportal.com) returned 88 audit records to us, and none had a contract address or code fingerprint. This repository will hold the missing link, with a source for every claim.

## What we are building

One small file per audited contract. A draft of the format, with invented values:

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
- **One file per contract.** Two contributors rarely edit the same file, so there are fewer conflicts.

## First version

It is finished when all of these are true:

- [ ] The format is written down, with a valid and an invalid example.
- [ ] An automatic check rejects missing fields and badly written addresses.
- [ ] Five real audits are recorded, each with evidence.
- [ ] The main tool can read all of them.

Planned layout:

```text
records/mainnet/    one JSON file per audited contract
schema/             the format, in JSON Schema
examples/           good and bad records
```

Records are JSON. No programming is needed to add one.

## Roadmap

| Stage | Work |
|---|---|
| 1 | Agree on the format |
| 2 | First five records and the automatic check |
| 3 | Work through public audit reports |
| 4 | Ask auditors to publish the hash in new reports |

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
