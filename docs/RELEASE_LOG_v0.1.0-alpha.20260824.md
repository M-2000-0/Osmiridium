# Release Log — v0.1.0-alpha.20260824

Date: 2026-08-24
Status: Alpha, not audited.

## Added

- CI / release / deploy / bench workflows in `.github/workflows/`.
- Release engineering register: `docs/RELEASE_ENGINEERING.md`.
- Couchdrop-sync status rows inline in each workflow.
- Deployment verification doc: `docs/deployment-verification.md`.
- Operations doc: `docs/operations.md`.
- Glossary: `docs/glossary.md`.
- FAQ: `docs/faq.md`.
- SPDZ protocol notes: `docs/protocol-specs/spdz.md`.
- API companion docs: `docs/api/api-reference.md`, `grpc-reference.md`.
- Architecture + threat model refresh: `docs/design/architecture.md`,
  `docs/design/threat-model.md`, `docs/design/benchmarks.md`.
- Runbook refresh: `docs/runbook.md`.
- README refresh.

## Known limitations

- Alpha. Not audited.
- Erasure does not reach backups/SIEM exports.
- Custom circuits over REST are not supported; use the CLI path.
- FHE prototype (`crates/fhe`) is gated behind `fhe-prototype` and out of
  scope for the main threat model pre-launch.
- Benchmarks are not yet a regression gate.
