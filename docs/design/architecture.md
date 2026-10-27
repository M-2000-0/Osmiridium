# Architecture

Osmiridium is a multi-party computation coordinator with a thin REST/gRPC API and a
CLI. Private data stays with the parties; the coordinator only ever sees additive shares
and MACs.

## Components

| Crate | Role |
|-------|------|
| `osmiridium-api` | REST + gRPC server, auth, rate limiting, session endpoints |
| `osmiridium-cli` | Operator interface: create/signing keys, sessions, execute, status |
| `osmiridium-coordinator` | Session lifecycle, participant consent, enforcement policy |
| `osmiridium-crypto` | BN254 scalar field, additive shares, MAC shares, zeroization |
| `osmiridium-network` | TCP transport, in-memory test channels, framing, TLS hooks |
| `osmiridium-protocol` | SPDZ-style protocol, circuit definitions, distributed run |
| `osmiridium-testing` | E2E harnesses, contract tests, matrix correctness tests |
| `osmiridium-fhe` | (prototype) FHE experiment, gated behind `fhe-prototype` |

## Data flow

1. Client creates a session via the API (or CLI).
2. Parties are added with an endpoint and role.
3. On execute, the coordinator drives the protocol: each party holds additive shares,
   MAC shares are accumulated and verified, the final result is reconstructed.
4. The coordinator never receives a party's private input — only shares and MACs.

## Persistence

- Sessions may be persisted to `{session_id}.json` under `OSMOSMPC_DATA_DIR`.
- Ephemeral sessions live in memory only.
- Audit log is a Blake3-committed append-only structure (in-memory + JSON-lines export).

## Transport

- TCP with length-prefixed framing.
- In-memory channels for tests.
- TLS/mTLS supported via `OSMOSMPC_TLS_ENABLED` and pinned fingerprints.

## Auth & limits

- API key auth (`x-api-key` header or `Authorization: Bearer`).
- Per-IP fixed-window rate limiting (default 60 req/min).
- Body limit 1 MiB; max message size 64 MiB.

## Observability

- `/health` liveness.
- `/metrics` (put behind internal firewall in prod).
- Panic hook logs to stderr; secrets are never logged.

## Deployment

- Docker image (multi-platform) in `release.yml` / `deploy.yml`.
- Compose for local/prod: `docker compose up -d`.
- SSH deploy via `deploy.yml` using `DEPLOY_HOST` / `DEPLOY_USER` / `DEPLOY_KEY`.

See `docs/RELEASE_ENGINEERING.md` for the full CI/CD matrix.
