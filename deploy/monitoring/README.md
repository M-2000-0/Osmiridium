# Monitoring

This folder is for operational observability glue, not for the MPC protocol itself.

## What lives here

- Prometheus scrape configuration
- Dashboard and datasource notes
- Alerting notes

## Current posture

Alpha.

Not audited.

Do not use for real secrets yet.

## Telemetry

Osmiridium ships with zero telemetry.

Any monitoring you add here is operator-chosen observability.

See `docs/compliance/zero-telemetry-proof.md`.

## Metrics endpoint

`GET /metrics` is auth-exempt by scrape convention.

It should be scraped internally only.

See `docs/security/metrics-hardening.md`.

## Transport and license

The same transport and license rules still apply:

- Inter-party transport is plaintext by default today. See `docs/decisions/001-tls-default.md`.
- License is BUSL-1.1 and source-available, not open source. See `docs/commercial/BUSL_TERMS.md`.

## What this folder is not

It is not a public monitoring surface.

It is not a telemetry export for Osmiridium.

It is not a substitute for the audit posture.
