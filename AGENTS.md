# Osmiridium — AGENTS.md

This workspace is the Osmiridium multi-party computation platform (Rust).
When an agent starts here, read `README.md` and these notes first.

Status: Reset complete. 15 of 16 documented reset tasks finished and committed.
Next: finish distributed tests, finalize orchestrator wiring, commit remaining
files, run red-green. Distributed tests expanded (2-party + wrong-input-count);
orchestrator wiring verified by inspection. Red-green deferred to build-capable host.

## How to build

```bash
cargo build --workspace
cargo test --workspace
```

CI lives in `.github/workflows/` (ci.yml, release.yml, deploy.yml, bench.yml).
Release engineering register is `docs/RELEASE_ENGINEERING.md`.

## Where things live

- `crates/api/` — REST + gRPC
- `crates/cli/` — CLI
- `crates/coordinator/` — session lifecycle
- `crates/crypto/` — BN254 scalar field, shares, MACs
- `crates/network/` — transport, channels
- `crates/protocol/` — SPDZ, circuits
- `crates/testing/` — harnesses, E2E, contract tests
- `docs/` — architecture, threat model, API, compliance, runbook

## Docs now on disk

positioning.md, compliance.md, troubleshooting.md, release-engineering.md,
deployment-verification.md, operations.md, glossary.md, faq.md,
architecture.md, threat-model.md, benchmarks.md, runbook.md,
openapi.yaml, api-reference.md, grpc-reference.md, spdz.md, README.md.

## Rules

- Don't commit secrets; use env or a secret store.
- Don't open public issues for security vulns — see `SECURITY.md`.
- Copy must never say "open source" — it's BUSL-1.1 source-available.
- Dashboard is the demo; screenshots are from the running server on port 8471.
