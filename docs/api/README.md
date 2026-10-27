# API Documentation

This is the entry point for the REST + gRPC API docs.

## Where to start

- **REST API:** see `docs/api/openapi.yaml` for the contract.
- **gRPC:** see `docs/api/grpc-reference.md`.
- **Auth and rate limiting:** see `crates/api/src/lib.rs` and `docs/troubleshooting.md#auth`.
- **Metrics:** see `crates/api/src/metrics.rs` and `docs/security/metrics-hardening.md`.

## Core surfaces

- `GET /health`
- `GET /metrics`
- `GET /sessions`
- `POST /sessions`
- `GET /sessions/:id`
- `POST /sessions/:id/participants`
- `POST /sessions/:id/execute`
- `GET /sessions/:id/results`
- `POST /sessions/:id/cancel`
- `DELETE /sessions/:id`

## Important limitations

- In v0.1.0-alpha, `POST /sessions/:id/execute` runs the default circuit.
  A non-empty request body is rejected with `422 custom_circuit_not_supported`.
  See `docs/api/custom-inputs-rest.md`.

## Companion docs

- Architecture: `docs/design/architecture.md`
- Threat model: `docs/design/threat-model.md`
- Compliance: `docs/compliance.md`
- Troubleshooting: `docs/troubleshooting.md`
- Release engineering: `docs/RELEASE_ENGINEERING.md`
