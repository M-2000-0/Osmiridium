# Terraform

This folder is for infrastructure automation stubs and notes, not a turnkey
deployment yet.

## Current posture

Alpha.

Not audited.

Do not use for real secrets yet.

## Status

This is a starting shape for infrastructure-as-code, not a complete deployment
manifesto.

## Security note

Any real Terraform variables, secrets, or provider credentials belong in the
deployment environment, not in the repo copy.

## Telemetry

Osmiridium ships with zero telemetry.

See `docs/compliance/zero-telemetry-proof.md`.

## Transport and license

The same transport and license rules still apply:

- Inter-party transport is plaintext by default today. See `docs/decisions/001-tls-default.md`.
- License is BUSL-1.1 and source-available, not open source. See `docs/commercial/BUSL_TERMS.md`.
