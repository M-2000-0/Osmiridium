# gRPC Reference

Osmiridium compiles a gRPC surface alongside the REST API from the same
session/participant/execution semantics. The protobuf definitions are
vendored in workspace; `protoc` is provided by `protoc-bin-vendored` (run
`cargo clean && cargo build` if you see `protoc not found`).

## Services

| Service | Purpose |
|---------|---------|
| SessionService | Create, list, get, delete, execute sessions |
| ParticipantService | Add/list participants per session |
| AuditService | Export Blake3-committed audit log |
| HealthService | Liveness |

## Ports

- REST: `OSMOSMPC_LISTEN_PORT` (default 8080)
- gRPC: `OSMOSMPC_GRPC_PORT` (default 50051)

## Auth

gRPC auth mirrors the REST API key model. Operators should gate gRPC behind
TLS/mTLS in production (`OSMOSMPC_TLS_ENABLED=1`).

## Example

```bash
# gRPC health check (conceptual)
grpcurl -plaintext localhost:50051 osmiridium.Health/Check
```

Full client code generation and examples are pending; in v0.1.0-alpha the
CLI and REST API are the primary interfaces. Track the gRPC coverage tasks
in the release register for parity status.

## Relationship to REST

Both surfaces share the same session lifecycle and enforcement policy. The
REST OpenAPI spec is authoritative for the REST shape at
`docs/api/openapi.yaml`; gRPC parity is tracked per endpoint in the release
engineering register.
