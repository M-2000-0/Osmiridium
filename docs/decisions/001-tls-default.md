# ADR 001 — TLS Default Posture

## Status

Draft.

## Context

Inter-party transport in Osmiridium is plaintext by default today, with TLS
enabled via `OSMOSMPC_TLS_ENABLED=true` and pinned fingerprint verification.
That worked for early local demos, but it is not a good default for anything
that touches a real network.

v0.2 needs an explicit decision and an honest code/docs/cut message around it.

## Options

### Option A — TLS opt-in, but make the warning impossible to miss

Keep the current default, but:
- warn prominently when TLS is off and the node is not bound to localhost,
- make the README and dashboard say clearly that plaintext is the default,
- require operators to opt in for any multi-machine run.

Pros:
- Smallest change to existing local workflows.
- Honors the current codebase state.

Cons:
- Still easy to accidentally run plaintext in the wrong place.
- “Default off” reads poorly for a privacy product unless the warning story is
  genuinely strong.

### Option B — TLS opt-out (on by default)

Make TLS the default for inter-party transport:
- estimator/fingerprint pinning enabled by default where certs exist,
- plaintext only as an explicit override for local/dev,
- docs and CLI reflect that the safe path is the default path.

Pros:
- Better match for the trust story.
- Less chance of an accidental plaintext deployment.

Cons:
- Bigger change to runtime ergonomics and local demos.
- Needs cert setup to be easy enough that the default is usable.

## Recommendation

For now: **Option A with a much stronger warning posture**, and a clearly stated
plan to move toward Option B once local cert ergonomics and the demo story are
ready. The honest line is: *plaintext is the default today; that is a known
limitation, not a design triumph.*

Do not say TLS is enabled by default until it actually is.

## Consequences

- README must not imply TLS is the default until it is.
- CLI and dashboard must not hide the plaintext default.
- The threat model and runbook must match the chosen posture exactly.
- Anyone evaluating the product from copy alone must not be misled about transport
  encryption status.
