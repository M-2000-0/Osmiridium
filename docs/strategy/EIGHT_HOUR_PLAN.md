# Osmiridium — 8-Hour Execution Plan

## Introduction
This plan advances Osmiridium's documented next steps (distributed tests, orchestrator wiring, red-green verification) within a single 8-hour window without compromising code integrity. All tasks are scoped to be verifiable; where build execution is blocked by the local environment, tasks are limited to code review and static checks.

## Timeline (8 hours)
- **Hour 0–1:** Baseline review — read coordinator/session and protocol/distributed modules; confirm wiring.
- **Hour 1–3:** Distributed test audit — run through existing TCP test in session.rs; identify gaps (failure paths, 2-party case, MAC tampering).
- **Hour 3–5:** Add missing distributed test scenarios (2-party happy path, mismatched inputs, MAC failure).
- **Hour 5–6:** Orchestrator wiring verification — trace execute_session_distributed end-to-end; confirm status transitions and persistence.
- **Hour 6–7:** Static checks — cargo fmt, clippy (if runnable); review diff for regressions.
- **Hour 7–8:** Commit, document outcomes, update AGENTS.md status.

## Task Breakdown
| # | Task | Owner | Output |
|---|------|-------|--------|
| 1 | Review orchestrator wiring | Dev | Confirmed execute_session_distributed calls session.execute_distributed |
| 2 | Audit distributed tests | Dev | Gap list |
| 3 | Add 2-party distributed test | Dev | New test in session.rs |
| 4 | Add MAC-failure negative test | Dev | New test |
| 5 | Verify status transitions | Dev | Code review note |
| 6 | Commit changes | Dev | Clean commit |

## Resources & Stakeholders
- Engineering (Rust, tokio, network) — primary executor.
- Coordinator maintainer — review.
- Stakeholders — progress update at hour 8.

## Risks & Mitigation
- **Build unavailable (env policy):** Mitigate by limiting to code review/static checks; defer red-green to a build-capable host.
- **Test flakiness (ports):** Use free_port() helper; retry on bind failure.
- **Scope creep:** Strictly follow AGENTS.md next steps; no new features.

## Summary
Integrity is preserved by scoping changes to tests and wiring verification, committing atomically, and deferring execution-dependent validation to a capable environment.
