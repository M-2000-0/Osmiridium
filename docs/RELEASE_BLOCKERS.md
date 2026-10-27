# Release Blockers — Decision Register

This is the human-decision surface for the 11 items tagged as Release Blockers
in `launch/tasks.csv`. It is the place where a task moves from “not started” to
a real state: done on disk, draft on disk, decision needed, or needs you.

Current workspace posture: the engineering scaffolding and the decision/draft
assets for the blocker set are on disk. The blocker set below is written as
explicit states, not vague drafts.

How to read this file:

- **Done on disk** — there is a real artifact in the workspace.
- **Draft on disk** — there is a drafted artifact, not a final decision.
- **Decision needed** — the answer is a choice, not more code.
- **Needs you** — requires real money, legal counsel, an account, or your call.

---

## RB-1 — Commission independent protocol/security audit

CSV ID: T00001
Priority: P0
Owner role: Cryptography Lead
Phase: Phase 0 — Pre-audit hardening
Effort: 120h
Status in register: Not started

Decision summary:
- Engage a reputable audit firm experienced with SPDZ-style MPC and Rust
  crypto/network crates.
- Scope: crypto, protocol, network (TLS/framing), coordinator, API auth,
  CLI key handling.
- Out of scope pre-launch: FHE prototype.

Current status:
- **Draft on disk.**
- The audit scope/RFP draft and a readiness statement exist on disk.
- The blocker still cannot be closed here because engaging a firm is a
  real-world act, not a docs task.

On-disk action:
- `docs/audit/RFP.md` is the draft audit-readiness package.
- Read that file and decide whether to engage a firm now or publish the
  alpha posture with a planned audit date range.

Explicit call:
- **Needs you.** Either commission an audit or publicly stand behind the
  alpha caveat with a documented plan.

---

## RB-2 — Decide TLS default posture for v0.2

CSV ID: T00002
Priority: P0
Owner role: Cryptography Lead
Phase: Phase 0 — Pre-audit hardening
Effort: 16h
Status in register: Not started

Decision summary:
- Today inter-party transport is plaintext by default, with TLS enabled via
  `OSMOSMPC_TLS_ENABLED=true` and fingerprint pinning.
- v0.2 must decide: TLS opt-out (on by default) or TLS opt-in with stronger
  warnings.
- The decision must be reflected end-to-end: README, CLI banner/warning,
  dashboard warning indicator, threat model, runbook.

Current status:
- **Decision needed.**
- `docs/decisions/001-tls-default.md` is the decision record.
- The honest posture is: plaintext is the default today, and the copy must
  not imply TLS is default until it is.

On-disk action:
- Read the ADR and choose one default now.
- If the chosen default is opt-in with stronger warnings, make the warning
  story impossible to miss across README, CLI, dashboard, threat model, and
  runbook.

Explicit call:
- **Decision needed.** Pick one posture and make the consequences real in
  code/docs/UI, not just in the ADR.

Recommended default:
- Keep opt-in for now with a much stronger warning posture, and state a plan
  to move toward opt-out once cert ergonomics and the local demo story are
  ready. Do not say TLS is enabled by default until it actually is.

---

## RB-3 — Close the /metrics auth-exemption foot-gun

CSV ID: T00003
Priority: P0
Owner role: API/Backend Engineer
Phase: Phase 0 — Pre-audit hardening
Effort: 12h
Status in register: Not started

Decision summary:
- `/metrics` is auth-exempt by Prometheus convention, but if it is reachable
  on a public interface it can leak session/participant cardinality.
- Fix: bind-address guard, startup warning when bound to `0.0.0.0` without
  firewall hints, and a documented recommendation to scrape internally.

Current status:
- **Draft on disk** for policy.
- **Decision needed** for the exact runtime behavior you want.

On-disk action:
- `docs/security/metrics-hardening.md` is the hardening contract.
- Read it and decide the exact warning/bind behavior you want to ship.

Explicit call:
- **Decision needed.** Decide whether the server warns on a risky bind and
  how visible that warning is, and decide whether the operator docs say
  “scrape internally only.”

Rule:
- `/metrics` is for internal scrape only. Do not expose it to the open
  internet.

---

## RB-4 — Expose per-party custom inputs via REST

CSV ID: T00004
Priority: P0
Owner role: API/Backend Engineer
Phase: Phase 0 — Pre-audit hardening
Effort: 40h
Status in register: Not started

Decision summary:
- Custom per-party inputs today flow through CLI/execute_distributed.
- REST-only deployments need a path to run real circuits with custom inputs.
- This may be a new REST flow or a documented multipart flow.

Current status:
- **Decision needed.**
- `docs/api/custom-inputs-rest.md` is the API decision doc.

On-disk action:
- Read the doc and decide whether REST-only custom inputs are a launch goal or
  whether CLI is the real path for now.

Explicit call:
- **Decision needed.** This is a real implementation task if REST-only custom
  inputs matter. If they do not, keep the honest limitation line and route
  custom work through the CLI.

Current limitation:
- In v0.1.0-alpha, `POST /sessions/:id/execute` runs the default circuit. A
  non-empty JSON body is rejected with `422 custom_circuit_not_supported`.
  That is intentional.

Recommendation for v0.1:
- Be explicit: REST execute runs the default circuit. If you need custom
  inputs, use the CLI path.

---

## RB-5 — Publish BUSL commercial-license terms page

CSV ID: T00005
Priority: P0
Owner role: Founder / PM
Phase: Phase 0 — Pre-audit hardening
Effort: 16h
Status in register: Not started

Decision summary:
- BUSL-1.1 is source-available, not open-source.
- Commercial use requires a separate license.
- Buyers need a public page that says what commercial use means, how to get a
  license, and what is not allowed.

Current status:
- **Draft on disk** for copy.
- **Needs you** for the actual commercial-terms decision and any legal review.

On-disk action:
- `docs/commercial/BUSL_TERMS.md` is the public terms page draft.
- Read it and decide whether to publish it as-is or after final terms/legal
  review.

Explicit call:
- **Needs you.** The license message is clear and should stay clear, but the
  final commercial terms are yours to set and review.

Core message:
- Osmiridium is source-available under BUSL-1.1, not open source.
- Commercial use beyond what BUSL-1.1 permits requires a separate license.
- Do not describe Osmiridium as “open source.”

---

## RB-6 — Build the zero-telemetry CI proof

CSV ID: T00010
Priority: P0
Owner role: SRE / Infra
Phase: Phase 0 — Pre-audit hardening
Effort: 24h
Status in register: Not started

Decision summary:
- The platform claims zero telemetry.
- CI needs a proof, not just a claim: the build/dependency tree must show no
  analytics/telemetry SDKs and the dashboard/console must be verifiable as
  offline-capable.

Current status:
- **Draft on disk** for wording/structure.
- **Decision needed** on what counts as “proof” in CI.

On-disk action:
- `docs/compliance/zero-telemetry-proof.md` is the proof doc.
- Read it and decide the exact CI job and acceptance criteria you want.

Explicit call:
- **Decision needed.** Decide whether the proof is “no telemetry deps in CI
  plus a documented outbound surface plus offline-capable console,” or whether
  you want stricter CI enforcement.

Claim:
- Osmiridium ships with zero telemetry. The coordinator does not phone home.
  The platform does not embed analytics SDKs.

What the proof is about:
- The shipped artifact and CI, not about any private deployment someone builds
  from source and then modifies.

---

## RB-7 — Rewrite launch-page.html hero per positioning.md

CSV ID: T00006
Priority: P1
Owner role: (copy/design)
Phase: Phase 0 — Pre-audit hardening
Effort: 24h
Status in register: Not started

Current status:
- **Draft on disk.**
- `docs/launch/hero-copy.md` is the hero copy draft.
- The dashboard/launch-page.html already implements much of the positioning
  story.

On-disk action:
- Read the hero copy draft and the dashboard page, then make the two tell the
  same story.

Explicit call:
- **Decision needed** on final wording and placement, not on whether the
  product is good enough to have a public face.

---

## RB-8 — Stand up the vulnerability-disclosure programme

CSV ID: T00007
Priority: P1
Owner role: (security)
Phase: Phase 0 — Pre-audit hardening
Effort: 12h
Status in register: Not started

Current status:
- **Draft on disk** for the public VDP page.
- **Decision needed** on rewards/credit policy.

On-disk action:
- `docs/security/VDP.md` is the public-facing VDP page.
- Read it and decide whether you offer a bounty/reward or not, and state it
  plainly.

Explicit call:
- **Decision needed.** Either you have a reward/credit policy or you do not.
  Say so plainly.

---

## RB-9 — Publish a public status page before beta

CSV ID: T00008
Priority: P1
Phase: Phase 1 — Private beta
Effort: 8h
Status in register: Not started

Current status:
- **Draft on disk** for the copy.
- **Needs you** for the actual SaaS/hosting choice and the production URL.

On-disk action:
- `docs/status/STATUS_PAGE_COPY.md` is the public status page copy.
- Read it and choose the hosting path.

Explicit call:
- **Needs you.** The copy is ready; the hosting/SaaS choice and production URL
  are yours.

---

## RB-10 — Assemble the buyer trust pack

CSV ID: T00009
Priority: P1
Phase: Phase 1 — Private beta
Effort: 16h
Status in register: Not started

Current status:
- **Draft on disk** for the pack contents.
- **Needs you** for final business/legal wording.

On-disk action:
- `docs/commercial/TRUST_PACK.md` is the buyer trust pack.
- Read it and decide whether it is publishable as a trust bundle now.

Explicit call:
- **Needs you.** The pack can be coherent now; final business/legal wording is
  yours.

---

## RB-11 — Publish the v0.1 benchmark report

CSV ID: T00011
Priority: P1
Phase: Phase 1 — Private beta
Effort: 16h
Status in register: Not started

Current status:
- **Draft on disk** for the report structure.
- **Decision needed** on numbers/source of truth.

On-disk action:
- `docs/benchmarks/BENCHMARK_REPORT_v0.1.md` is the benchmark report draft.
- Read it and decide whether this is a baseline document or a results
  announcement.

Explicit call:
- **Decision needed.** If there are no firm numbers yet, publish it as a
  baseline document, not a victory lap.

---

## Summary table

| ID | CSV | Title | State |
|----|-----|-------|-------|
| RB-1 | T00001 | Audit | Draft on disk / needs you |
| RB-2 | T00002 | TLS default | Decision needed |
| RB-3 | T00003 | /metrics foot-gun | Draft on disk / decision on behavior |
| RB-4 | T00004 | Custom inputs via REST | Decision needed / API draft on disk |
| RB-5 | T00005 | BUSL terms page | Draft on disk / needs you |
| RB-6 | T00010 | Zero-telemetry CI proof | Draft on disk / decision on proof |
| RB-7 | T00006 | Launch-page hero | Draft on disk |
| RB-8 | T00007 | Vulnerability-disclosure programme | Draft on disk / decision on rewards |
| RB-9 | T00008 | Public status page | Draft on disk / needs you for hosting |
| RB-10 | T00009 | Buyer trust pack | Draft on disk / needs you for terms |
| RB-11 | T00011 | v0.1 benchmark report | Draft on disk |

This file is the place to convert register rows into reality. When a row moves
from “Not started” to a real state, update both this file and the register if
you are tracking status there.
