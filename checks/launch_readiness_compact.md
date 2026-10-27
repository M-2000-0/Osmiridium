# Compact Launch Readiness

This is a real, small launch-readiness list. It is not the 59k-row register.

The register is a work backlog. This list is the part that matters for shipping
a coherent public-facing alpha.

## Build and runtime baseline

- [ ] Workspace builds cleanly on the machine/environment used to ship.
- [ ] `cargo test --workspace` runs and the current core tests pass.
- [ ] Matrix harness and API contract tests can run and are interpreted correctly.

Status: blocked on the Windows build/linker environment.

## P0 blocker set

- [ ] RB-1 audit: readiness package ready; engaging a firm or declaring alpha posture is still a real-world act.
- [ ] RB-2 TLS default: ADR decision recorded; exact warning/bind behavior still needs a call and possible code/CLI work.
- [ ] RB-3 /metrics: policy is clear; exact startup warning/bind behavior still needs a call.
- [ ] RB-4 custom inputs REST: decision doc is final; implementation is either deferred or done later.
- [ ] RB-5 BUSL terms: public terms page is ready; final commercial terms and legal review are still yours.
- [ ] RB-6 zero-telemetry proof: proof doc and CI sketch are ready; final CI proof definition is still a decision.

## Public-facing coherence

- [ ] README, positioning, hero copy, trust pack, VDP, troubleshooting, compliance, and release engineering tell the same story on transport, telemetry, audit posture, erasure, and license.
- [ ] Dashboard/launch-page.html is aligned to the same public-facing doc set.
- [ ] The live verification panel is coherent with what the product actually claims.

Status: mostly aligned in docs; dashboard copy still needs a final coherence pass.

## Launch assets

- [ ] VDP published with explicit reward/credit stance.
- [ ] Status page copy ready; hosting/SaaS and production URL still needed.
- [ ] Trust pack coherent and publishable where the product is describable.
- [ ] Benchmark report published as a baseline, not a fake results announcement.
- [ ] Hero copy finalized and placed.

## Honest limitations to keep visible

- Alpha.
- Not audited.
- Erasure does not reach backups/SIEM exports.
- Transport default is plaintext today.
- Zero telemetry is about the shipped artifact and CI.

## What is not on this list

- The 59,640-row register is not a launch meter.
- Protocol correctness, security, dashboard, reliability, smoke, deployment, and docs families in that register are real work, but they are a runway problem, not a "is the public face coherent" problem.
