# Osmiridium Launch Readiness Checklist

Generated from a live codebase audit. Total items: 5192
Status: - [ ] pending, - [x] done.

Legend: each line is one tracked task. Categories map to repo areas.

## Release Blocker Decision Surface

The 11 CSV Release Blockers are not tracked only as checklist lines. They also
have a decision register at `docs/RELEASE_BLOCKERS.md`.

That file maps each blocker to one of:
- Done on disk
- Draft on disk
- Decision needed
- Needs you

If you want a fast launch-readiness read, start there.

## 0. Release Blockers (must fix before launch)

- [x] 1. Enable CI: add .github/workflows/ci.yml with build, test, clippy, fmt, and cargo audit jobs
- [x] 2. Wire the gRPC server into the shipped binary (CLI verify command)
- [x] 3. Add authentication middleware to REST and gRPC APIs
- [x] 4. Add rate limiting to all API endpoints
- [x] 5. Enforce max_message_size in TcpTransport frame reader to prevent length-prefix abuse
- [x] 6. Encrypt the TCP transport (TLS with fingerprint pinning via TlsConfig; plaintext by default, enable via OSMOSMPC_TLS_ENABLED=true)
- [x] 7. Add metrics endpoint (Prometheus) and wire metrics crate
- [x] 8. Add structured/JSON logging option to tracing subscriber
- [x] 9. Add panic hook that logs context before panic=abort kills the process
- [x] 10. Write LICENSE file matching BUSL-1.1 declared in Cargo.toml
- [x] 11. Publish Cargo.lock (do not gitignore for a binary workspace)
- [x] 12. Complete FHE mul (currently UnsupportedOperation) or gate it behind a feature flag
- [x] 13. Make REST GET /sessions/:id/results return real results instead of empty array
- [x] 14. Make REST get_session return real name and num_participants
- [x] 15. Reconcile DEPLOYMENT.md mTLS claims with actual plaintext transport
- [x] 16. Create docs/design/architecture.md
- [x] 17. Create docs/design/threat-model.md
- [x] 18. Create docs/api/openapi.yaml
- [x] 19. Create SECURITY.md with vulnerability reporting policy
- [x] 20. Create CONTRIBUTING.md
- [x] 21. Create CHANGELOG.md
- [x] 22. Remove "to be implemented" placeholders in crates/cli/src/lib.rs and crates/testing/src/lib.rs
- [x] 23. Make cargo bench runnable (add criterion.workspace=true to osmiridium-testing; requires build fix for toolchain)
- [x] 24. Make create-session persist sessions (currently in-memory only)
- [x] 25. Make execute connect to the coordinator API instead of simulating locally
- [x] 26. Implement keygen certificate/CA generation in the CLI
- [x] 27. Populate deploy/kubernetes manifests or clearly mark it unshipped
- [x] 28. Populate deploy/terraform or clearly mark it unshipped
- [x] 29. Validate endpoint strings before use in AddParticipant
- [x] 30. Set request-body size limits on REST endpoints
- [x] 31. Add authorization to add_participant (any anonymous caller can claim any role)
- [x] 32. Remove unused dependencies (tokio-tungstenite, quinn, x509-parser, tokio-cron-scheduler) or use them
- [x] 33. Replace Identity::verify self-HMAC with a real signature/trust scheme
- [x] 34. Add FHE scheme evaluation unit tests and mul path
- [x] 35. Document that TransportType TcpNoise is a label; enforce consistency
- [x] 36. Create scripts/ directory content (setup, keygen, certs) or remove
- [x] 37. Create tests/bench content or remove empty placeholder
- [x] 38. Verify docker-compose party services actually participate in a real MPC run
- [x] 39. Create .github/dependabot.yml for dependency updates
- [x] 40. Add SECURITY.md and .github/SECURITY.md
- [x] 41. Create AGENTS.md for contributors
- [x] 42. Add deny.toml (cargo-deny) for license/advisory policy
- [x] 43. Create rustfmt.toml and enforce rustfmt in CI
- [x] 44. Create clippy.toml and enforce clippy -D warnings in CI
- [x] 45. Define environment separation (dev/staging/prod) for compose and k8s
- [x] 46. Add TLS options to CLI verify command (certs at runtime)
- [x] 47. Add config file support (TOML) to complement env vars
- [x] 48. Expose remaining config fields via env (max_rounds, malicious, api.enabled, api.listen_addr)
- [x] 49. Make SessionConfig defaults actually consumed by runtime paths
- [x] 50. Replace "In a real implementation" prototype comments in FHE scheme with implemented paths or feature flags
- [x] 51. Make comparison gates (Equal/GreaterThan) work or return clear errors in both online phases
