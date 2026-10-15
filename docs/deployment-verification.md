# Deployment Verification

Every production deploy goes through the `deploy.yml` pipeline:

1. Build + push canary Docker image to GHCR.
2. SSH deploy to production with `DEPLOY_HOST` / `DEPLOY_USER` / `DEPLOY_KEY`.
3. `docker compose pull && docker compose up -d --remove-orphans`.
4. Health check: `curl -f http://localhost:8080/health`.
5. Log + resource verification (`docker compose logs --tail 20`, `docker stats`).

## Pre-deploy checklist

- [ ] CI green on `main`
- [ ] Version bumped in `Cargo.toml` + `README.md`
- [ ] Changelog updated
- [ ] Docker image builds locally: `docker build -t osmiridium:test .`
- [ ] Health endpoint responds: `curl -sf http://localhost:8080/health`
- [ ] Metrics endpoint is behind internal firewall in prod

## Post-deploy verification

```bash
# Liveness
curl -sf http://localhost:8080/health

# Session lifecycle smoke test
export KEY="${OSMOSMPC_API_KEY:-changeme}"
BASE="http://localhost:8080"
SID=$(curl -s -X POST $BASE/sessions -H "x-api-key: $KEY" \
  -H 'Content-Type: application/json' -d '{"num_parties":3}' | jq -r .id)
curl -s -X POST $BASE/sessions/$SID/participants -H "x-api-key: $KEY" \
  -H 'Content-Type: application/json' \
  -d '{"party_id":"p1","name":"Party 1","endpoint":"127.0.0.1:9000","role":"party"}'
curl -s -X POST $BASE/sessions/$SID/execute -H "x-api-key: $KEY" \
  -H 'Content-Type: application/json' -d '{}'
curl -s $BASE/sessions/$SID/results -H "x-api-key: $KEY"

# Audit export
curl -s $BASE/sessions/$SID/audit -H "x-api-key: $KEY"

# Erasure
curl -s -X DELETE $BASE/sessions/$SID -H "x-api-key: $KEY"
curl -s -o /dev/null -w "%{http_code}" $BASE/sessions/$SID -H "x-api-key: $KEY"
# expect 404
```

## Rollback

```bash
cd /opt/osmiridium
docker compose pull
docker compose up -d --remove-orphans
docker image prune -f
```

## Monitoring

- `/health` liveness.
- `/metrics` behind internal firewall.
- Coordinator logs via stdout/stderr; secrets never logged.
- SIEM export of audit JSON-lines per retention policy (default 30d,
  `scripts/backup.sh`).

## Relationship to release register

The deploy workflow is one of four release-engineering workflows. The
verification above is the human-readable form of the deploy row = the
`deploy.yml` health check + log verification steps.
