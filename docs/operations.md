# Operations

Operational procedures for running Osmiridium in dev and production.

## Environments

| Environment | Purpose | Access |
|-------------|---------|--------|
| Dev | Local Docker + CLI during development | Developer |
| Staging | Pre-prod validation before release | Limited |
| Production | Live coordinator + API + dashboard | Restricted |

## Secrets

- `OSMOSMPC_API_KEY` — required in production, no default.
- `GPG_PRIVATE_KEY` / `GPG_PASSPHRASE` — release signing.
- `DEPLOY_HOST` / `DEPLOY_USER` / `DEPLOY_KEY` — SSH deploy.
- TLS cert material in `data/certs/` when `OSMOSMPC_TLS_ENABLED=1`.

Never commit secrets. Use environment injection or a secret store.

## Backups

```bash
scripts/backup.sh
```

Default retention is 30 days. SIEM/backup exports rotate per policy;
erasure via `DELETE /sessions/:id` does not reach them.

## Restore

```bash
scripts/restore.sh /path/to/backup.tar.gz
```

## Cert rotation

1. Generate new cert material in `data/certs/`.
2. Update `OSMOSMPC_TLS_ENABLED=1` + pinned fingerprints.
3. Restart coordinator + API.
4. Verify health and a full session lifecycle.

## Checklist (per release)

- [ ] `cargo fmt --check`
- [ ] `cargo clippy -D warnings`
- [ ] `cargo test --workspace`
- [ ] `cargo deny check licenses` + `cargo deny check bans`
- [ ] `cargo audit`
- [ ] Docker build + Trivy scan
- [ ] Health + session lifecycle smoke test post-deploy

## Game day

Run a chaos exercise: kill the coordinator mid-session, restore from backup,
confirm audit log integrity via Blake3 commitment, confirm erasure semantics.

See `docs/runbook.md` for startup and troubleshooting, and
`docs/RELEASE_ENGINEERING.md` for the CI/CD matrix.
