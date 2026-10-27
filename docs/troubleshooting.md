# Troubleshooting

Quick pointers for the most common self-serve issues.

## Auth

The API uses API key auth via `x-api-key` or `Authorization: Bearer`.

If you get `401 unauthorized`:

- Check that `OSMOSMPC_API_KEY` is set on both client and server.
- Send the key via `x-api-key: $KEY` or `Authorization: Bearer $KEY`.
- Remember the demo default is `changeme` in dev only.

See `crates/api/src/lib.rs` and `docs/compliance.md`.

## Rate limited

If you get `429 too many requests`:

- Back off 60s.
- Reduce batch size.
- Or raise `OSMOSMPC_RATE_LIMIT` on the server.

See `docs/compliance.md`.

## Execution failed

If a session execution fails:

- Check `GET /sessions/:id` for status.
- Ensure participants were added.
- Retry if the session is still in a runnable state.

See `docs/api/custom-inputs-rest.md` for the custom-input limitation.

## Custom circuits over REST

In v0.1.0-alpha, `POST /sessions/:id/execute` runs the default circuit.

A non-empty request body is rejected with `422 custom_circuit_not_supported`.

If you need custom inputs, use the CLI path.

See `docs/api/custom-inputs-rest.md`.

## Transport

Inter-party transport is plaintext by default today, with TLS available via config.

Do not assume TLS is the default.

See `docs/decisions/001-tls-default.md`.

## Telemetry

Osmiridium ships with zero telemetry.

The coordinator does not phone home.

See `docs/compliance/zero-telemetry-proof.md`.

## Erasure

`DELETE /sessions/:id` removes a session from memory and its persisted file.

Erasure metadata stays in the audit log because integrity requires it.

Backups and SIEM exports are out of scope of the endpoint. Rotate them yourself.

See `docs/compliance.md`.

## Metrics exposure

`/metrics` is auth-exempt by scrape convention. It should be scraped internally only.

If the endpoint might be exposed, the server should warn at startup and the operator
docs must say so plainly.

See `docs/security/metrics-hardening.md`.

## Security issues

Do not open public issues for vulnerabilities.

Use `SECURITY.md` and `docs/security/VDP.md`.

## Version

Version: 0.1.0-alpha | Last updated: 2026-08-24
