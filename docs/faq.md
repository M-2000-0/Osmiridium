# FAQ

## What is Osmiridium?

A multi-party computation platform. Parties hold additive shares of private
values; MACs prove nobody cheated; the coordinator sees nothing — and neither
do we (zero telemetry, source-auditable, air-gap-ready).

## Who can see my data?

Nobody outside the parties. The coordinator only sees shares and MACs, never
raw inputs. The platform ships with zero telemetry.

## Can I leave with my data?

Yes. Sessions, audit logs, and results are exportable as plain JSON. Portable
Ed25519 identities and open formats mean nothing you produced is wrapped in a
proprietary envelope.

## Is it open source?

No. It is source-available under BUSL-1.1. Copy should say "source-available,
audit-friendly," never "open source."

## Is it audited?

Not yet. This is alpha. Do not use it for real secrets.

## What protocol does it use?

SPDZ-family, malicious security, MAC-verified. One protocol story: no distro-war
deck. See `docs/protocol-specs/spdz.md`.

## Does the coordinator see my inputs?

No. Inputs stay as additive shares; the coordinator only orchestrates shares and
MAC verification.

## What about erasure / right to be forgotten?

`DELETE /sessions/:id` removes the session from memory and deletes its persisted
file. Erasure metadata stays in the Blake3 audit log — that's required for
integrity, and we say so plainly. Backups/SIEM exports rotate per retention
policy and are out of scope of the endpoint.

## Can I run it offline?

Yes. The dashboard and local CLI work air-gapped. That's a positioning feature,
not just an engineering quirk.

## Custom circuits?

Use the CLI path in v0.1.0-alpha. The REST `POST /sessions/:id/execute` runs the
default circuit (sum-then-square); a non-empty body is rejected with 422.

## TLS?

Supported via `OSMOSMPC_TLS_ENABLED=1` with pinned fingerprints. mTLS is the
production posture. See the runbook and threat model.

## What about commercial use?

BUSL-1.1 requires a separate license for commercial use. See `LICENSE`.

## How do I report a security issue?

Email `security@osmiridium.tech` or open a private GitHub advisory. Do not open
a public issue. See `SECURITY.md`.

## Where do I start?

```bash
git clone https://github.com/osmiridium/osmiridium.git
cd osmiridium
cargo build --workspace
cargo test --workspace
```
