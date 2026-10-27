# Docker Deployment

This is the default deployment path for Osmiridium’s coordinator/API.

## What this image is

A containerized coordinator + API server. It is the normal way to run the app in
a hosted or local Docker environment.

## Current posture

Alpha.

Not audited.

Do not use it for real secrets yet.

## Transport

Inter-party transport is plaintext by default today, with TLS available via config.

See `docs/decisions/001-tls-default.md`.

## Telemetry

Osmiridium ships with zero telemetry.

See `docs/compliance/zero-telemetry-proof.md`.

## License

Osmiridium is source-available under BUSL-1.1, not open source.

See `docs/commercial/BUSL_TERMS.md`.

## Local run

Use `docker compose up` for a local stack.

See `docker-compose.yml`.

## Production note

Any deployment-specific secrets, bind addresses, firewall rules, and TLS setup are
operational decisions and belong in the deployment environment, not in generic copy.
