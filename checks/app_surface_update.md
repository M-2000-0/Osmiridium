# App Surface Update

This pass improved the app-facing surface without touching the build blocker.

## What was improved

- `deploy/docker/README.md` — coherent with the current posture.
- `deploy/monitoring/prometheus.yml` — coherent with zero-telemetry and /metrics hardening.
- `deploy/monitoring/README.md` — new, coherent observability boundary doc.
- `deploy/n8n/README.md` — coherent with platform posture and license/transport rules.
- `deploy/terraform/README.md` — coherent with current posture.
- `dashboard/serve.py` — cleaner, self-documenting local server script.
- `dashboard/index.html` — coherent console entry point that points at the launch page and docs.

## What this does not claim

- It does not fix the build blocker.
- It does not prove the app compiles or tests pass on this machine.
- It does not make the deploy manifests turnkey.

## What is still open

- Build/test baseline on this machine.
- Dashboard/launch-page.html still needs a final coherence pass to match the same
  public-facing doc set as the rest of the site.
- Several P0 blocker items still need a decision or a real-world act.
- Stale-file cleanup is still a decision list, not an execution pass.
