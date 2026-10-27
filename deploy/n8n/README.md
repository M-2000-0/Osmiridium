# n8n Automation Workflows

This is the automation layer for operational glue work, not part of the MPC
protocol itself.

## What lives here

Workflow definitions and notes for things like:

- lead intake
- payment follow-ups
- proposal acceptance
- weekly reporting
- invoicing

## Current posture

These workflows are operational helpers.

They do not change the core security posture of the platform.

## Security note

Any workflow that touches secrets, keys, or private endpoints must be treated as
part of the operational security boundary.

Do not put real API keys, coordinator credentials, or coordinator API keys into
workflow defaults or screenshots.

## Telemetry

Osmiridium ships with zero telemetry.

That claim is about the shipped platform and CI. It is not a claim about whatever
automation tooling an operator connects on their own.

See `docs/compliance/zero-telemetry-proof.md`.

## Transport and license

The same transport and license rules still apply:

- Inter-party transport is plaintext by default today. See `docs/decisions/001-tls-default.md`.
- License is BUSL-1.1 and source-available, not open source. See `docs/commercial/BUSL_TERMS.md`.

## What is not here yet

This folder is not a turnkey automation stack.

It is a place to keep automation definitions and notes until they are worth
publishing as a real integration story.
