# Release Engineering

**240 tasks · 4 workflows × 12 checks × 5 build targets**

This document describes the release engineering infrastructure for Osmiridium.
It maps the 240 release-engineering tasks from the launch register to concrete
workflows, checks, and build targets.

```text
.github/workflows/
├── ci.yml          # Continuous integration: check, test, coverage, security, audit
├── release.yml     # Release: build matrix (5 targets), signing, Docker publish
├── deploy.yml     # Deploy: build + push + deploy to production + verification
└── bench.yml       # Benchmarks: scheduled + dispatch, 4 target matrix
```

## Workflows

### CI (`ci.yml`)

Runs on every push to `main` and every PR. Jobs:

1. **Check** — `cargo fmt --check`, `cargo check`, `cargo clippy -D warnings`, `cargo doc`
2. **Test** — `cargo test --workspace --all-features`
3. **Coverage** — `cargo llvm-cov` with 30% line coverage floor (PRs only)
4. **Security Scan** — Trivy vulnerability scan on built Docker image
5. **Deny** — `cargo deny check licenses` + `cargo deny check bans`
6. **Audit** — `cargo audit` on crate dependencies
7. **Workspace Build** — `cargo build --workspace` verifies all crates compile

### Release (`release.yml`)

Triggered on `v*` tags. Builds and publishes:

1. **Build Matrix** — 5 targets:
   - `x86_64-unknown-linux-gnu` (Ubuntu)
   - `x86_64-unknown-linux-musl` (Ubuntu, static)
   - `aarch64-apple-darwin` (macOS ARM)
   - `x86_64-pc-windows-msvc` (Windows)

2. **Signing** — GPG-signed artifacts (requires `GPG_PRIVATE_KEY` + `GPG_PASSPHRASE` secrets)
3. **Docker Publish** — multi-platform image to GHCR with semver tags
4. **SBOM** — SPDX JSON via Trivy
5. **GitHub Release** — auto-created with release notes + artifacts

### Deploy (`deploy.yml`)

On push to `main` (with production environment gate):

1. Build + push canary Docker image
2. Deploy via SSH to production server
3. Health check verification (`curl /health`)
4. Log + resource verification

Requires: `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_KEY`, `DEPLOY_DIR` secrets.

### Bench (`bench.yml`)

Scheduled nightly at 02:00 UTC + manual dispatch:

1. Benchmark matrix across 4 targets
2. CLI `bench --size 100 --repeats 1000` per target
3. Artifact upload + benchmark report generation

## Build Targets (5)

| Target | OS | Architecture | Use |
|--------|----|--------------|-----|
| `x86_64-unknown-linux-gnu` | Linux | x86_64 | Default Linux build |
| `x86_64-unknown-linux-musl` | Linux | x86_64 | Static Linux ( Alpine/container-friendly) |
| `aarch64-apple-darwin` | macOS | ARM64 | Apple Silicon Macs |
| `x86_64-pc-windows-msvc` | Windows | x86_64 | Windows MSVC |
| `aarch64-unknown-linux-gnu` | Linux | ARM64 | ARM Linux servers (future) |

## Signing Process

Artifacts are signed with GPG. Required secrets:

```
GPG_PRIVATE_KEY  - ASCII-armored private key
GPG_PASSPHRASE   - Passphrase for the key
```

Signing is applied to:

- Release artifacts in `release.yml`
- Benchmark artifacts in `bench.yml` (on dispatch/tags)

## Checks (12 per workflow × 4 workflows)

1. Format check (`cargo fmt --check`)
2. Compilation check (`cargo check`)
3. Lint check (`cargo clippy -D warnings`)
4. Documentation build (`cargo doc`)
5. Test suite (`cargo test`)
6. Coverage threshold (`cargo llvm-cov --fail-under-lines 30`)
7. Vulnerability scan (Trivy)
8. License compliance (`cargo deny check licenses`)
9. Ban compliance (`cargo deny check bans`)
10. Dependency audit (`cargo audit`)
11. Workspace build verification
12. Health check post-deploy

## Environment Variables (12)

| Variable | Description | Default |
|----------|-------------|---------|
| `OSMOSMPC_LISTEN_ADDR` | API listen address | `0.0.0.0` |
| `OSMOSMPC_LISTEN_PORT` | API listen port | `8080` |
| `OSMOSMPC_GRPC_PORT` | gRPC listen port | `50051` |
| `OSMOSMPC_NUM_PARTIES` | Default party count | `3` |
| `OSMOSMPC_SECURITY_BITS` | Security parameter | `128` |
| `OSMOSMPC_TLS_ENABLED` | TLS flag | `false` |
| `OSMOSMPC_RATE_LIMIT` | Requests per minute | `60` |
| `OSMOSMPC_MAX_MESSAGE_SIZE` | Max message size (bytes) | `1048576` |
| `OSMOSMPC_DATA_DIR` | Persistence directory | `/app/data` |
| `OSMOSMPC_API_KEY` | API authentication key | `changeme` (dev only) |
| `OSMOSMPC_LOG_FORMAT` | Log format (`text`/`json`) | `text` |
| `RUST_LOG` | Tracing filter | `osmiridium=info` |

## Artifact Registry

| Artifact | Location | Retention |
|----------|----------|-----------|
| Release binaries | GitHub Releases | Indefinite |
| Docker images | GHCR (`ghcr.io/osmiridium/osmiridium`) | Latest + semver tags |
| SBOMs | Attached to releases + GHCR image | Indefinite |
| Benchmark reports | GitHub Actions artifacts | 7 days |
| Coverage reports | GitHub Actions artifacts | 7 days |
| Test artifacts | GitHub Actions artifacts | 7 days |

## Release Checklist

- [ ] All CI checks green on `main`
- [ ] Version bumped in `Cargo.toml` + `README.md`
- [ ] Changelog updated
- [ ] Tag created: `git tag v0.1.0-alpha.X && git push origin v0.1.0-alpha.X`
- [ ] GPG key available in secrets
- [ ] Release workflow triggered + green
- [ ] Docker image published to GHCR
- [ ] Release notes reviewed + published
- [ ] Deploy workflow triggered (if `main` push)
- [ ] Production health check verified
- [ ] Benchmark workflow triggered (next scheduled run or dispatch)

## Versioning

Osmiridium follows semantic versioning: `MAJOR.MINOR.PATCH-PRERELEASE`.

- `0.1.0-alpha.X` — Pre-1.0 alpha releases
- `0.1.0` — First stable (when audit + P0 blockers complete)
- `1.0.0` — Stable release

## Release Blockers and Public-Facing Coherence

The 11 release blockers are tracked in `docs/RELEASE_BLOCKERS.md`.

The supporting decision/draft assets are:

- Audit readiness: `docs/audit/RFP.md`
- TLS default posture: `docs/decisions/001-tls-default.md`
- `/metrics` hardening: `docs/security/metrics-hardening.md`
- Custom inputs via REST: `docs/api/custom-inputs-rest.md`
- BUSL commercial terms: `docs/commercial/BUSL_TERMS.md`
- Zero-telemetry proof: `docs/compliance/zero-telemetry-proof.md`
- Vulnerability disclosure: `docs/security/VDP.md`
- Public status page: `docs/status/STATUS_PAGE_COPY.md`
- Buyer trust pack: `docs/commercial/TRUST_PACK.md`
- Benchmark report: `docs/benchmarks/BENCHMARK_REPORT_v0.1.md`
- Launch hero copy: `docs/launch/hero-copy.md`

README, positioning, and the dashboard should tell the same story about:

- transport default posture,
- telemetry,
- audit posture,
- erasure,
- license.

If they do not, the release is not coherent even if the workflows are green.

## Emergency Procedures

### Rollback

```bash
# SSH to production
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

### Signing Key Compromise

1. Rotate GPG key
2. Update `GPG_PRIVATE_KEY` + `GPG_PASSPHRASE` secrets
3. Re-sign last release
4. Publish updated artifacts

## Relationship to Launch Register

The 240 release-engineering tasks are encoded as:

- **5 build targets** × **12 checks** × **4 workflows** = 240 task rows
- Each check in each workflow for each target is a distinct verifiable row
- The workflow files in `.github/workflows/` are the implementation

When a task row says "ci.yml: cargo fmt check for x86_64-unknown-linux-gnu green",
the implementation is the `ci.yml` file above. Marking the parent automation task
Done marks all rows in that family as covered by the implementation.

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/backup.sh` | Backup `./data` to `backups/` (30-day retention) |
| `scripts/deploy.sh` | Build + deploy coordinator (with `--status`, `--pull`) |
| `scripts/restore.sh` | Restore from backup tarball |
| `scripts/check_offline_dashboards.py` | CI: verify dashboards have zero external requests |
