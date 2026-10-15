# Vulnerability Disclosure Programme — Draft Page

## Reporting a vulnerability

Do not open a public issue for security vulnerabilities.

Email: `security@osmiridium.tech`

Or use the private GitHub security advisory flow:
`Security → Report a vulnerability`.

Please include:
- Description, impact, and reproduction steps
- Affected version or commit
- Proof-of-concept if available

We aim to acknowledge within 48 hours and to provide a fix or mitigation within
14 days where feasible. We follow coordinated disclosure — please allow us to
publish a fix before public disclosure.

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
Whether we offer any bounty or formal reward is a separate policy decision; if we
have one, it belongs here. If we do not, say so plainly rather than hinting.

## For operators

See `SECURITY.md` and `docs/runbook.md` for hardening and rotation procedures.
Report suspected incidents through the same security contact.

---

This draft is placeholder copy until the reward/credit policy and any public
programme details are finalized. It should not be published as final until then.
