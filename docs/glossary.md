# Glossary

- **MPC / SMPC** — Multi-party computation: parties jointly compute a function
  over private inputs without revealing those inputs to each other.
- **Additive share** — A value split into pieces that sum to the original.
- **MAC** — Message authentication code; in SPDZ, a MAC over a shared value
  lets parties detect cheating without revealing inputs.
- **SPDZ** — A family of MPC protocols with MAC-based malicious security.
- **Coordinator** — The Osmiridium process that schedules protocol steps and
  verifies MACs. It never sees private inputs.
- **Party** — A participant holding a share of the inputs and MAC key material.
- **Session** — A single computation run: creation, participant add, execute,
  results, audit, erasure.
- **Circuit** — The function being computed (e.g., sum-then-square in the
  default circuit).
- **Audit log** — Blake3-committed append-only record of session events.
- **Erasure** — `DELETE /sessions/:id` removes the session from memory and its
  persisted file; erasure metadata remains in the audit log.
- **BUSL-1.1** — Business Source License 1.1; source-available, not
  open-source. Commercial use requires a separate license.
- **mTLS** — Mutual TLS; both client and server present certificates.
- **SBOM** — Software bill of materials; SPDX JSON generated per release.
- **GHCR** — GitHub Container Registry; Docker images are published here.
- **Trivy** — Vulnerability scanner used in CI on the Docker image.
- **cargo-deny** — License and ban checking for Rust dependencies.
- **cargo-audit** — Vulnerability auditing for Rust crate dependencies.
