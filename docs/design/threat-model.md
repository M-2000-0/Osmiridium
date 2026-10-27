# Threat Model

## Assets

| Asset | Description | Protection goal |
|-------|-------------|-----------------|
| A-1 Private inputs | Party private values (shares never leave party) | Confidentiality + integrity |
| A-2 MAC key material | SPDZ alpha, MAC shares | Integrity of computation |
| A-3 Session state | Session metadata, participants, results | Integrity, availability |
| A-4 Audit log | Blake3-committed record of session events | Tamper evidence |
| A-5 API keys | `OSMOSMPC_API_KEY` | Auth, rate limit abuse prevention |
| A-6 TLS material | Certs, pinned fingerprints | Transport confidentiality/integrity |

## Goals

- G-1: Parties cannot learn each other's private inputs from shares alone.
- G-2: Coordinator cannot reconstruct private inputs from shares + MACs.
- G-3: MAC verification detects cheating parties (within protocol assumptions).
- G-4: Audit log is tamper-evident; modification is detectable.
- G-5: Unauthorized API access is blocked by key + rate limiting.

## Assumptions

- Semi-honest parties by default; malicious variant planned.
- Transport must be encrypted (mTLS) for confidentiality beyond shares.
- Coordinator is a dumb referee — never an analytics funnel (zero telemetry).

## Threats & mitigations

| Threat | Impact | Mitigation |
|--------|--------|------------|
| T-1 Compromised coordinator reads shares | Partial input reconstruction risk | Shares alone are not inputs; MACs protect integrity; TLS protects transport |
| T-2 Capture of API key | Unauthorized session control | Strong key, rate limiting, rotate per runbook |
| T-3 Network eavesdropping | Share interception | mTLS, pinned fingerprints |
| T-4 Audit log tampering | Loss of accountability | Blake3 commitment chain |
| T-5 Malicious party cheating | Wrong result | MAC verification, future malicious-mode protocol |
| T-6 Denial of service | Availability | Rate limiting, body/message limits |

## Out of scope (pre-launch)

- FHE prototype (`crates/fhe`, gated behind `fhe-prototype`).
- Side-channel analysis of scalar-field operations.
- Formal verification of the full protocol stack.

## Mapping to controls

- API key auth + rate limiting: `crates/api/src/lib.rs`
- Body limit 1 MiB, max message 64 MiB: `crates/network/src/tcp.rs`
- Blake3 audit log: coordinator
- Panic hook, secret zeroization: `crates/cli/src/main.rs`, `zeroize` crate
- CI: `cargo audit`, `cargo deny`, Trivy — `.github/workflows/ci.yml`

See `SECURITY.md` for disclosure and hardening checklist.
