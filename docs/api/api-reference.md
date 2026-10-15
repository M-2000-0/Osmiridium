# API Reference

The Osmiridium API is a REST surface over the coordinator, with gRPC as a
compile-time target. Auth is via `x-api-key` or `Authorization: Bearer`.

## Base URL

- Dev: `http://localhost:8080`
- Prod: `https://api.osmiridium.tech`

## Authentication

Include one of:

```
x-api-key: <key>
Authorization: Bearer <key>
```

Rate limit: 60 req/min per IP by default (`OSMOSMPC_RATE_LIMIT`).

## Endpoints

### `GET /health`

Liveness check. Returns `{"status":"ok"}`.

### `GET /metrics`

Internal metrics. Keep behind a firewall in production.

### `GET /sessions`

List sessions. Optional query `?state=<state>`.

### `POST /sessions`

Create a session. Body:

```json
{
  "num_parties": 3
}
```

Returns `201` with the session object including `id`.

### `GET /sessions/:id`

Get a single session.

### `DELETE /sessions/:id`

Erase a session. Removes it from memory and deletes its persisted file.
Running sessions must be cancelled first (409). Erasure is 404-idempotent.
Erasure metadata is recorded in the Blake3 audit log.

### `GET /sessions/:id/participants`

List participants for a session.

### `POST /sessions/:id/participants`

Add a participant.

```json
{
  "party_id": "p1",
  "name": "Party 1",
  "endpoint": "127.0.0.1:9000",
  "role": "party"
}
```

### `POST /sessions/:id/execute`

Execute the session default circuit (sum-then-square). In v0.1.0-alpha, a
non-empty JSON body is rejected with `422 custom_circuit_not_supported`.
Custom circuits use the CLI (`osmiridium-cli execute --session <id>`).

### `GET /sessions/:id/results`

Get results for a completed session.

### `GET /sessions/:id/audit`

JSON-lines export of the session's Blake3-committed audit log.

## Status codes

| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 204 | Erased |
| 401 | Missing/invalid API key |
| 404 | Session not found |
| 409 | Session must be cancelled before erasure |
| 422 | Custom circuit not supported over REST yet |
| 429 | Rate limited |
| 500 | Execution error |

## Errors

Errors are JSON with a `hint` field when relevant. Example:

```json
{
  "error": "unauthorized",
  "hint": "set OSMOSMPC_API_KEY on server and client"
}
```

## gRPC

gRPC is compiled from the same surface; the gRPC reference lives at
`docs/api/grpc-reference.md`. In v0.1.0-alpha, the CLI is the primary path
for custom circuits and advanced session control.
