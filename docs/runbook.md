# Runbook

## Startup

```bash
# Coordinator + API
OSMOSMPC_API_KEY=$(openssl rand -hex 32) \
OSMOSMPC_DATA_DIR=./data \
cargo run -p osmiridium-api

# CLI
cargo run -p osmiridium-cli -- --help
```

## Health

```bash
curl -sf http://localhost:8080/health
# -> {"status":"ok"}
```

## Session lifecycle

```bash
KEY="${OSMOSMPC_API_KEY:-changeme}"
BASE="http://localhost:8080"

# Create
SID=$(curl -s -X POST $BASE/sessions -H "x-api-key: $KEY" \
  -H 'Content-Type: application/json' -d '{"num_parties":3}' | jq -r .id)

# Add participants
curl -s -X POST $BASE/sessions/$SID/participants -H "x-api-key: $KEY" \
  -H 'Content-Type: application/json' \
  -d '{"party_id":"p1","name":"Party 1","endpoint":"127.0.0.1:9000","role":"party"}'

# Execute default circuit
curl -s -X POST $BASE/sessions/$SID/execute -H "x-api-key: $KEY" \
  -H 'Content-Type: application/json' -d '{}'

# Results
curl -s $BASE/sessions/$SID/results -H "x-api-key: $KEY"
```

## TLS

```bash
# Enable when certs exist in data/certs/
OSMOSMPC_TLS_ENABLED=true \
OSMOSMPC_API_KEY=... \
cargo run -p osmiridium-api
```

Verify fingerprint matches `cert_fingerprint` in `crates/network/src/cert.rs:166`.

## Backup / restore

```bash
# Backup (30-day retention handled by scripts/backup.sh)
scripts/backup.sh

# Restore
scripts/restore.sh /path/to/backup.tar.gz
```

## Logs

- Coordinator logs to stdout/stderr via panic hook.
- Secrets are never logged; field elements in errors are redacted.
- `/metrics` behind internal firewall in prod.

## Hardening

- Set `OSMOSMPC_API_KEY` (no default in prod).
- Enable `OSMOSMPC_TLS_ENABLED=1`, pin peer cert fingerprints.
- Run `cargo audit` / `cargo deny check` in CI.
- Rotate certs/keys per this runbook.

## Emergency

### Rollback

```bash
cd /opt/osmiridium
docker compose pull
docker compose up -d --remove-orphans
```

### Hotfix

1. Fix on branch from `main`
2. PR + merge
3. Tag new version
4. Release workflow publishes fix
5. Deploy workflow rolls out

See `docs/RELEASE_ENGINEERING.md` for full CI/CD.
