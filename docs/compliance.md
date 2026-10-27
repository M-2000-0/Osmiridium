# Compliance

## Data handling

The coordinator never sees private inputs. It only ever sees additive shares and
MACs.

The audit log stores session metadata, participant endpoints, and hashed transcript
entries — no plaintext inputs.

## Retention

The audit log is an in-memory structure plus an optional export.

Operators should ship audit data to SIEM and retain it per policy.

By default, retention is 30 days via `scripts/backup.sh`.

## Deletion

GDPR/CCPA deletion is implemented via `DELETE /sessions/:id`.

That endpoint:

- removes the session from memory,
- deletes its persisted file,
- and records the erasure itself in the Blake3-committed audit log.

Running sessions must be cancelled first. Erasure is idempotent for unknown ids.

Backups and SIEM exports are out of scope of the endpoint. Rotate them per
retention policy.

See `docs/commercial/TRUST_PACK.md`.

## License

Osmiridium is source-available under BUSL-1.1.

Commercial use beyond BUSL-1.1 requires a separate license.

See `docs/commercial/BUSL_TERMS.md` and `LICENSE`.

Third-party licenses are tracked via `deny.toml`.

See `docs/RELEASE_ENGINEERING.md`.

## Transport

Inter-party transport is plaintext by default today, with TLS available via config.

See `docs/decisions/001-tls-default.md`.

## Telemetry

Osmiridium ships with zero telemetry.

See `docs/compliance/zero-telemetry-proof.md`.

## Security controls

Controls are mapped in `docs/design/threat-model.md`.

Key controls include:

- API key auth and rate limiting
- request body limits
- message size limits
- Blake3-committed audit log
- panic hook and secret zeroization

## Export control

No export-controlled crypto beyond standard BN254.

Operators in restricted jurisdictions should review local regulations.

## Responsible disclosure

See `SECURITY.md` and `docs/security/VDP.md`.

Do not file public issues for vulnerabilities.
