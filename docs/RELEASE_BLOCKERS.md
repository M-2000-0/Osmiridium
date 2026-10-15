# Release Blockers — Decision Register

This is the human-decision surface for the 11 items tagged as Release Blockers
in `launch/tasks.csv`. It is the place where a task moves from “not started” to
a real state: done on disk, draft on disk, decision needed, or needs you.

Current workspace posture: most of the engineering scaffolding is on disk, but
the trust-facing and decision-facing blockers are mostly still “Not started” in
the register.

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
- **Decision needed.**
- We can draft the audit RFP/scope and the readiness statement on disk, but
  we cannot commission it here.

On-disk action:
- Draft `docs/audit/RFP.md` and a readiness statement.
- Mark as **Draft on disk** until you engage a firm.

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
- We can draft an ADR and the supporting copy now.

On-disk action:
- Add `docs/decisions/001-tls-default.adoc` (or `.md`) with the two options,
  the recommendation, and the rollout plan.
- Mark as **Draft on disk** until the decision is made.

Recommended default:
- Keep opt-in for now but harden the warning path and make the “plaintext is
  the default” line impossible to miss. Flip to opt-out only when the ergonomics
  and docs are ready and the default is expressible honestly.

---

## RB-3 — Close the /metrics auth-exemption foot-gun

CSV ID: T00003
Priority: P0
Owner role: API/Backend Engineer
Phase: Phase 0 — Pre-audit hardening
Effort: 12h
Status in register: Not started

Decision summary:
- `/metrics` is auth-exempt by Prometheus convention, but if it is reachable on
  a public interface it can leak session/participant cardinality.
- Fix: bind-address guard, startup warning when bound to `0.0.0.0` without
  firewall hints, and a documented recommendation to scrape internally.

Current status:
- **Draft on disk** for policy.
- **Decision needed** for the exact runtime behavior you want.

On-disk action:
- Add `docs/security/metrics-hardening.md`.
- State the rule plainly: `/metrics` is for internal scrape only; the server must
  warn if it might be exposed.
- Mark as **Draft on disk** until the bind/warning behavior is finalized in code.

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
- We can draft the API shape and tradeoff, but this is real implementation work.

On-disk action:
- Draft `docs/api/custom-inputs-rest.md` with the proposed surface and the
  v0.1-alpha limitation line.
- Mark as **Draft on disk** until implemented.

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
- Add `docs/commercial/BUSL_TERMS.md` with draft terms, FAQ, and the
  “not open source” stance.
- Mark as **Draft on disk**.

---

## RB-6 — Build the zero-telemetry CI proof

CSV ID: T000010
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
- Add `docs/compliance/zero-telemetry-proof.md` and a CI job sketch.
- Keep the claim tied to evidence: no telemetry deps, offline checker, and a
  clearly bounded definition of “telemetry.”

---

## RB-7 — Rewrite launch-page.html hero per positioning.md

CSV ID: T00006
Priority: P1
Owner role: (copy/design)
Phase: Phase 0 — Pre-audit hardening
Effort: 24h
Status in register: Not started

Decision summary:
- The launch page hero needs to match positioning: concrete, falsifiable,
  “verify” as the verb, honest limitation lines.

Current status:
- **Draft on disk** for the hero copy and the limitation lines.
- **Decision needed** on final wording and placement.

On-disk action:
- Draft hero copy in `docs/launch/hero-copy.md` and reference
  `dashboard/launch-page.html`.
- Mark as **Draft on disk**.

---

## RB-8 — Stand up the vulnerability-disclosure programme

CSV ID: T00007
Priority: P1
Owner role: (security)
Phase: Phase 0 — Pre-audit hardening
Effort: 12h
Status in register: Not started

Decision summary:
- You already have `SECURITY.md` with a disclosure process and contact path.
- The VDP items are mainly: explicit scope, reward/credit policy if any,
  safe-harbor language, and a public-facing page that matches `SECURITY.md`.

Current status:
- **Draft on disk** for the public VDP page.
- **Decision needed** on rewards/credit policy.

On-disk action:
- Add `docs/security/VDP.md` that mirrors and extends `SECURITY.md`.
- Mark as **Draft on disk**.

---

## RB-9 — Publish a public status page before beta

CSV ID: T00008
Priority: P1
Phase: Phase 1 — Private beta
Effort: 8h
Status in register: Not started

Decision summary:
- Before beta, there should be a public status page: what is up, what is known,
  what is planned, and how to contact for issues.
- This is partly copy and partly a hosting/integration choice.

Current status:
- **Draft on disk** for the copy.
- **Needs you** for the actual SaaS/hosting choice and the production URL.

On-disk action:
- Add `docs/status/STATUS_PAGE_COPY.md`.
- Mark as **Draft on disk**; mark the hosting decision as **Needs you**.

---

## RB-10 — Assemble the buyer trust pack

CSV ID: T00009
Priority: P1
Phase: Phase 1 — Private beta
Effort: 16h
Status in register: Not started

Decision summary:
- A buyer trust pack is the bundle that answers: what is this, how does it stay
  private, what is audited, what is your license posture, what is your security
  posture, how do you handle erasure, how do I leave.

Current status:
- **Draft on disk** for the pack contents.
- **Needs you** for final business/legal wording.

On-disk action:
- Add `docs/commercial/TRUST_PACK.md` with the section outline and draft copy.
- Mark as **Draft on disk**.

---

## RB-11 — Publish the v0.1 benchmark report

CSV ID: T00011
Priority: P1
Phase: Phase 1 — Private beta
Effort: 16h
Status in register: Not started

Decision summary:
- Publish a benchmark report that matches the benchmark workflow and the
  current CLI bench story.
- Be honest that benchmarks are directional until structured CI output is wired.

Current status:
- **Draft on disk** for the report structure.
- **Decision needed** on numbers/source of truth.

On-disk action:
- Add `docs/benchmarks/BENCHMARK_REPORT_v0.1.md`.
- Mark as **Draft on disk**.

---

## Summary table

| ID | CSV | Title | State |
|----|-----|-------|-------|
| RB-1 | T00001 | Audit | Decision needed / draft RFP on disk |
| RB-2 | T00002 | TLS default | Decision needed / ADR draft on disk |
| RB-3 | T00003 | /metrics foot-gun | Draft on disk / decision on behavior |
| RB-4 | T00004 | Custom inputs via REST | Decision needed / API draft on disk |
| RB-5 | T00005 | BUSL terms page | Draft on disk / needs you for terms |
| RB-6 | T00010 | Zero-telemetry CI proof | Draft on disk / decision on proof |
| RB-7 | T00006 | Launch-page hero | Draft on disk |
| RB-8 | T00007 | Vulnerability-disclosure programme | Draft on disk / decision on rewards |
| RB-9 | T00008 | Public status page | Draft on disk / needs you for hosting |
| RB-10 | T00009 | Buyer trust pack | Draft on disk / needs you for terms |
| RB-11 | T00011 | v0.1 benchmark report | Draft on disk |

This file is the place to convert register rows into reality. When a row moves
from “Not started” to a real state, update both this file and the register if
you are tracking status there.
