# SPDZ Protocol Notes

Osmiridium implements an SPDZ-family two/three-party computation with
malicious-security MAC verification.

## Scalar field

Private values are elements of the BN254 scalar field
(`ark-bn254` / `ark-ff`). Shares are additive: a value `v` is split into
shares `v_i` such that `sum(v_i) = v`.

## MAC

Each party holds a MAC share. The MAC key `alpha` is shared; party `i`'s MAC
share for value share `share_i` is `alpha_i * share_i`. During verification,
parties check that `sum(mac_i) = alpha * sum(share_i)`.

The `AuthenticatedShare` type in `crates/crypto/src/mac/mod.rs` carries a
share + MAC share + party ID. The `authenticate` constructor provides a
simplified per-share MAC that is verified during the protocol.

## Roles

- **Coordinator:** schedules protocol steps, verifies MACs, reconstructs the
  final result. Never sees private inputs — only shares and MACs.
- **Parties:** hold input shares, interact with the coordinator and each
  other per the protocol steps.

## Protocol steps (simplified)

1. Input phase: each party commits additive shares of its input.
2. Computation phase: circuit gates are evaluated over shares.
3. MAC verification: parties verify the MAC relationship; cheating is detected.
4. Reconstruction: the result is reconstructed from final shares.

## Assumptions

- Semi-honest by default; malicious variant planned.
- Transport confidentiality requires TLS/mTLS.
- The coordinator is a dumb referee — no analytics, no telemetry.

## Limitations

- Custom circuits over REST are not yet supported; use the CLI path.
- FHE prototype (`crates/fhe`) is a separate experiment, gated behind
  `fhe-prototype`. It is out of scope for the SPDZ threat model pre-launch.

## References

- Threat model: `docs/design/threat-model.md`
- Architecture: `docs/design/architecture.md`
- API: `docs/api/openapi.yaml`
