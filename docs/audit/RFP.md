# Audit Scope and Readiness Package

## Why this exists

Osmiridium is source-available and audit-friendly, but it is not yet audited.

If we are asking anyone to trust it beyond evaluation, the audit question is not
optional.

This document is the draft scope we can hand to a firm and the readiness statement
we can point at.

## Current posture

- Alpha.
- Not audited.
- Protocol family: SPDZ-style, MAC-verified, malicious-security story planned.
- Transport: plaintext default today, TLS/mTLS available. See ADR 001.

## Recommended scope

### Cryptography

- Scalar field arithmetic and share construction.
- MAC key material handling and MAC verification invariants.
- Zeroization and secret handling.

### Protocol

- Key agreement, offline triple generation, online phase ordering.
- Input sharing, computation, and output reconstruction.
- MAC check failure behavior and error paths.

### Network and transport

- Framing and message-size limits.
- TLS/fingerprint pinning behavior.
- Replay, reordering, and message-integrity assumptions.

### Coordinator and API

- Session lifecycle and persistence.
- Auth and rate limiting.
- Audit log integrity and erasure semantics.

### CLI

- Key handling and any exposed sensitive material.
- Config and environment default behavior.

### Out of scope pre-launch

- FHE prototype, gated behind `fhe-prototype`.

## What a firm should receive

- Source access.
- Threat model and architecture docs.
- API spec.
- Build and run instructions.
- The zero-telemetry posture document.
- The TLS default decision document when finalized.

## What we should ask for

- A written report with findings and severity.
- A remediation discussion with dates.
- A summary we can publish in security docs.
- Optional: coordinated disclosure language for any findings.

## Readiness statement

Osmiridium is an alpha multi-party computation platform.

It is source-available and audit-friendly.

As of this draft, it has not been independently audited.

We are preparing for an audit of the crypto, protocol, network, coordinator, API,
and CLI surface.

Until then, do not use it for real secrets.

## Explicit decision needed

This package is ready to hand to a firm.

What is not done here is the act of engaging one.

That is a real-world decision and a real-world act. It is not a docs task.
