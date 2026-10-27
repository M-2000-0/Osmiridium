# ADR 001 — TLS Default Posture

## Status

Decision record.

## Context

Inter-party transport in Osmiridium is plaintext by default today, with TLS
enabled via `OSMOSMPC_TLS_ENABLED=true` and pinned fingerprint verification.

That worked for early local demos. It is not a good default for anything that
touches a real network.

v0.2 needs an explicit decision and an honest code/docs/UI message around it.

## Decision

For now, keep TLS opt-in, but make the plaintext-default warning impossible to
miss.

The honest line is: plaintext is the default today. That is a known limitation,
not a design triumph.

Do not say TLS is enabled by default until it actually is.

## Why this decision

Option A was chosen because it is the smallest change to existing local workflows
and it honors the current codebase state.

It is not chosen because plaintext is preferred. It is chosen because the default
change to opt-out requires cert ergonomics and a demo story that are not yet ready
to support the default honestly.

## What changes because of this decision

### README

README must not imply TLS is the default until it is.

### CLI

CLI must not hide the plaintext default.

If TLS is off and the node is not bound to localhost, the warning should be
prominent.

### Dashboard

Dashboard must not hide the plaintext default.

If there is a transport indicator, it should reflect reality.

### Threat model

Threat model and runbook must match the chosen posture exactly.

### Anyone evaluating from copy alone

Anyone evaluating the product from copy alone must not be misled about transport
encryption status.

## Plan to revisit

Move toward TLS opt-out once:

- local cert ergonomics are good enough,
- and the demo story can support TLS as the default without misleading anyone.

Until then, the default is plaintext, and the warning story is the mitigation.

## Consequences

- Plaintext default today is a limitation to manage, not a feature to advertise.
- The warning path is the short-term fix.
- The default can change later, but only when the docs and UX can tell the truth
  about it.
