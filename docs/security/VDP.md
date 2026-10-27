# Vulnerability Disclosure Programme

## Report a vulnerability

Do not open a public issue for security vulnerabilities.

Email: `security@osmiridium.tech`

Or use the private GitHub security advisory flow:
`Security → Report a vulnerability`.

Please include:

- Description, impact, and reproduction steps
- Affected version or commit
- Proof-of-concept if available

## What we aim to do

We aim to acknowledge reports within 48 hours and to provide a fix or
mitigation within 14 days where feasible.

We follow coordinated disclosure. Please allow us to publish a fix before
public disclosure.

## Scope

In scope:

- `crates/crypto`
- `crates/protocol`
- `crates/network` — TLS and framing
- `crates/coordinator` — policy and authorization
- `crates/api` — authentication and validation
- `crates/cli` — key handling

Out of scope pre-launch:

- FHE prototype, gated behind `fhe-prototype`

## What we ask

- Give us a chance to fix before public disclosure.
- Do not demand immediate public exposure as a condition of reporting.
- Do not use the report as a chance to exploit or damage live systems.

## What you get

We follow coordinated disclosure and will credit reporters if you want credit.

We do not currently offer a public bounty programme. If we change that policy,
this page will be updated to say so plainly.

## For operators

See `SECURITY.md` and `docs/runbook.md` for hardening and rotation procedures.

Report suspected incidents through the same security contact.
