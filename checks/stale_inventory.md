# Stale File Inventory

This is a decision file for the leftover files that are not part of the core
deliverable set.

It is not a deletion script. It is a coherence/cleanup decision list.

## Probably keep

- `dashboard/` — public face assets.
- `launch/` — dashboard.html, generate_tasks.py, LAUNCH_MASTER_INDEX.md, tasks.csv,
  snapshots.
- `scripts/check_offline_dashboards.py` — CI-relevant offline dashboard check.
- `deploy/kubernetes/` and `deploy/terraform/` — deployment stubs.
- `docs/ux/` — UX direction and element docs.
- `checks/` — coherence checks for this pass.
- `crates/api/src/bench.rs` and `crates/protocol/src/counters.rs` — code, not
  scratch.

## Probably archive or remove

These are plausibly leftover from earlier planning/experiments and may not belong
next to the core deliverable set:

- `911.md`
- `911.md.bak`
- `DESIGN.md`
- `ECOMMERCE_ANALYSIS.md`
- `api_err.log`
- `api_out.log`
- `privacy_mpc_investment_report.md`

## Why this matters

A launch-facing workspace should not read like a pile of random drafts.

If a file is not part of the product story or the current task set, it should
either be clearly useful, clearly archived, or removed.

## Decision needed

- Keep, archive, or remove each item in the "probably archive or remove" list.
- If archived, put it somewhere that does not sit at the repo root next to the
  deliverable set.
- If removed, make sure nothing important was inside it first.
