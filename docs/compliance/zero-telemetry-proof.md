# Zero-Telemetry Proof

## Claim

Osmiridium ships with zero telemetry.

The coordinator does not phone home.

The platform does not embed analytics SDKs.

## What this means in practice

- No analytics or telemetry SDKs in any crate.
- No background outbound calls from the coordinator or dashboard as part of the
  product.
- Local operations that can run air-gapped stay local.
- Any future opt-in metrics are a build flag, default off, and documented as such.

## The proof shape

A zero-telemetry claim is only credible if it is tied to something checkable.

### 1. Dependency audit

CI runs a check for known telemetry/analytics crates and fails on presence.

The same check is visible in the CI log, not only in a private note.

### 2. Network surface audit

The shipped code paths for coordinator, API, CLI, and dashboard are reviewed for
outbound network calls beyond what the product actually needs.

Inter-party traffic, audit export, and operator-configured endpoints are the
expected exceptions. Everything else is treated as suspicious.

### 3. Dashboard/console offline capability

The console and local CLI surfaces can be used without any required external
dependency at runtime.

If any external resource is ever needed, it is documented and bounded.

## What this is not

This is not a proof that the software is bug-free.

This is not a proof that a deployment is secure if the operator misconfigures it.

This is not a claim that nobody can add telemetry later. It is a claim about what
ships.

## Acceptance for the register

- CI check for telemetry/analytics deps is present and visible.
- Documented list of expected outbound surface, and a rule that anything else is
  a defect.
- Dashboard/console offline behavior is documented and demonstrable.

## CI job sketch

The CI proof should include at least this:

- A dependency check that fails if a known telemetry/analytics crate appears in
  the resolved tree.
- A visible log artifact so the proof is not only a private note.
- A documented rule for the expected outbound surface.

If you want stronger enforcement, add a CI step that flags any unexpected outbound
behavior in the build or test environment.

That decision is the remaining part of this blocker.

## Honest limitation

The proof is about the shipped artifact and CI, not about any private deployment
someone builds from source and then modifies.

If a deployment adds its own telemetry, that is not Osmiridium’s posture to defend.
