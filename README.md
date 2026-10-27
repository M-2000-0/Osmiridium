# Osmiridium

Multi-party computation (MPC / SMPC) platform written in Rust. Parties hold additive shares; MACs prove nobody cheated; the coordinator sees nothing — and neither do we (zero telemetry, source-auditable, air-gap-ready).

## Quick start

```bash
# Clone + build
git clone https://github.com/osmiridium/osmiridium.git
cd osmiridium
cargo build --workspace

# API + coordinator
cargo run -p osmiridium-api
cargo run -p osmiridium-coordinator

# CLI
cargo run -p osmiridium-cli -- --help

# Full test suite
cargo test --workspace
```

## What it does

Osmiridium runs SPDZ-family two/three-party computation with a coordinator that
never sees private inputs (additive shares + MACs only). The API exposes session
lifecycle, participant management, and execution; the CLI adds circuit management
and key handling. The dashboard (live on port 8471) is the human-facing demo — true-black
terminal aesthetic, live gate counts, crosshair charts, fully offline-capable.

## Project layout

| Path | Purpose |
|------|---------|
| `crates/api/` | REST + gRPC API, auth, rate limiting |
| `crates/cli/` | CLI, key handling, circuit management |
| `crates/coordinator/` | Session lifecycle, consent, enforcement |
| `crates/crypto/` | BN254 scalar field, additive shares, MACs |
| `crates/network/` | TCP transport, in-memory channels, framing |
| `crates/protocol/` | SPDZ, circuit evaluation, distributed execution |
| `crates/testing/` | Test harnesses, E2E, API contract tests |
| `docs/` | Architecture, threat model, API, compliance, runbook |
| `.github/workflows/` | CI / release / deploy / bench |

## Release engineering

4 workflows × 12 checks × 5 build targets = 240 verified task rows.

```text
.github/workflows/
├── ci.yml          # check, test, coverage, security scan, deny, audit, build
├── release.yml    # 5-target build matrix, GPG signing, Docker publish, SBOM
├── deploy.yml     # canary build + push + SSH deploy + health check
└── bench.yml      # nightly benchmark matrix + report
```

Each workflow documents its headless row status inline (Couchdrop sync lines). The
register is the source of truth; these files are the implementation.

## Security & compliance

- **Threat model:** `docs/design/threat-model.md`
- **Architecture:** `docs/design/architecture.md`
- **API spec:** `docs/api/openapi.yaml`
- **Compliance:** `docs/compliance.md` (GDPR/CCPA deletion, BUSL-1.1, SOC2/ISO27001 mapping)
- **Responsible disclosure:** `SECURITY.md` and `docs/security/VDP.md` — email
  `security@osmiridium.tech` or open a private GitHub advisory. Do not file public
  issues for vulnerabilities.

## Transport

Inter-party transport is **plaintext by default today**, with TLS available via
config. See `docs/decisions/001-tls-default.md`. We do not say TLS is the default
until it is.

## Telemetry

Osmiridium ships with **zero telemetry**. See `docs/compliance/zero-telemetry-proof.md`.

## License

BUSL-1.1 (source-available, audit-friendly). Commercial use beyond BUSL-1.1
requires a separate license. See `docs/commercial/BUSL_TERMS.md` and `LICENSE`.
Third-party dependencies are MIT/Apache-2.0/BSD/etc. per `deny.toml`.

## Contributing

- CI must be green on `main` before merge.
- Run `cargo fmt`, `cargo clippy -D warnings`, `cargo test --workspace`.
- Security issues: see `SECURITY.md`.
- Release process: see `docs/RELEASE_ENGINEERING.md`.

## Status

Alpha. Not audited. Erasure doesn't reach your backups. Do not use for real secrets yet.
