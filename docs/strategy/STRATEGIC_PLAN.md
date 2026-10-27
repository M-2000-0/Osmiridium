# Osmiridium — Comprehensive Strategic Plan & 10-Year Evolution Roadmap

**Document version:** 1.0
**Prepared:** 2026-10-27
**Status:** Strategic planning artifact (not a product spec)
**License context:** BUSL-1.1 source-available; commercial use requires separate license

---

## 1. Executive Summary

Osmiridium is a Rust-based multi-party computation (MPC/SMPC) platform implementing SPDZ-family protocols over the BN254 scalar field, with additive secret sharing, MAC-based cheating detection, and a coordinator that never observes private inputs. It ships a REST+gRPC API, a CLI, and a web dashboard, with zero telemetry and an air-gap-ready posture. The repository is at alpha: 15 of 16 documented reset tasks are complete; distributed tests and orchestrator wiring remain.

### Key findings
- **Strengths:** Rust memory safety + performance, BN254 field, MAC-based integrity, zero telemetry, BUSL-1.1 source-auditable posture, offline-capable dashboard.
- **Weaknesses:** Alpha maturity, plaintext transport by default, no third-party audit, limited party count (2–3), incomplete distributed test coverage, no commercial licensing engine yet.
- **Opportunities:** Rising demand for privacy-preserving computation in finance, healthcare, and government; regulatory pressure (GDPR, CCPA, emerging AI-data rules); gap between research-grade MPC tooling and production-grade platforms.
- **Threats:** Well-funded competitors (Partisia, Inpher, Duality, Zama), standardization risk, performance gap vs. optimized frameworks, key-management liability, regulatory fragmentation.

### Recommendations
1. Complete distributed tests and orchestrator wiring within 6 months; ship v0.2 alpha with TLS-by-default opt-in hardening.
2. Pursue SOC2 Type I readiness and an external security review before any production data claim.
3. Target 2–3 design-partner deployments in regulated verticals by month 12.
4. Invest in performance engineering (SIMD, batching, network pipelining) to close the gap with Zama/Partisia.
5. Define a commercial licensing and support tier before year 2.

---

## 2. Market Context & Trends

### 2.1 MPC market overview
Multi-party computation allows multiple parties to jointly compute a function over their inputs without revealing those inputs. Demand is driven by:
- Data-sovereignty regulations (GDPR Art. 5/25, CCPA/CPRA, Schrems II).
- Cross-institutional analytics (banks, insurers, pharma).
- Privacy-preserving ML (federated + MPC hybrid).
- Government/defense use cases.

*Observation:* Public market-size estimates vary widely ($0.5B–$3B by 2028 depending on scope). *Speculation:* Consolidation around 3–5 vendors by 2029, with open-source/community tiers and enterprise tiers.

### 2.2 Competitive landscape
| Vendor | Focus | Differentiator |
|--------|-------|----------------|
| Zama | FHE + MPC | Concrete library, TFHE |
| Partisia | MPC platform | Blockchain-anchored MPC |
| Inpher | Enterprise MPC | SecretFlow-adjacent |
| Duality | Data collaboration | Privacy-preserving analytics |
| Osmiridium | Rust SPDZ, zero telemetry | Air-gap, source-auditable, BUSL |

*Observation:* Most competitors are either research-first or enterprise-sales-first; few occupy the "auditable, air-gap, developer-first" niche.

### 2.3 Technology trends
- Rust adoption in security-critical infra (memory safety, no GC).
- BN254/BLSS12-381 as standard pairing-friendly curves.
- SPDZ-family (MAC-based) as dominant malicious-security protocol.
- Shift from 2-party to n-party and from semi-honest to malicious.
- Hardware acceleration (GPU/ASIC) for field ops emerging but immature.

---

## 3. SWOT Analysis

### Strengths
- Rust: memory safety, performance, modern tooling.
- BN254 scalar field with well-understood security.
- MAC-based cheating detection (malicious security posture).
- Coordinator sees only shares+MACs (information-theoretic input privacy).
- Zero telemetry; air-gap-ready; source-auditable (BUSL-1.1).
- Clean crate separation (crypto/protocol/network/coordinator/api/cli/fhe/testing).

### Weaknesses
- Alpha maturity; no production track record.
- Plaintext transport default (TLS opt-in).
- 2–3 party limit; no n-party generalization yet.
- Incomplete distributed test coverage.
- No external audit or SOC2.
- No commercial licensing/support tier defined.
- Single-maintainer bus factor risk.

### Opportunities
- Regulated-vertical design partners (finance, healthcare, gov).
- Privacy-preserving ML inference as a service.
- Compliance-driven procurement (GDPR, HIPAA, FedRAMP-adjacent).
- Open-standards participation (MPC standardization efforts).
- Educational/academic adoption (source-available, well-documented).

### Threats
- Incumbent vendors with funding and sales channels.
- Performance gap on large circuits.
- Key-management and operational liability.
- Regulatory fragmentation across jurisdictions.
- Talent scarcity (Rust + crypto + distributed systems).
- BUSL-1.1 friction for some adopters.

---

## 4. Timeframe Plans

### 4.1 Six months (0–6 mo): Stabilize & Harden
**Goal:** Ship v0.2.0-alpha with green distributed tests and hardened transport.

Milestones:
- M1 (mo 1–2): Finish distributed test harness; orchestrator wiring complete.
- M2 (mo 2–3): TLS-by-default for inter-party transport; config hardening.
- M3 (mo 3–4): External security review (scoped); fix findings.
- M4 (mo 4–5): API contract test matrix green; OpenAPI updated.
- M5 (mo 5–6): v0.2.0-alpha release; changelog; signed artifacts.

Metrics:
- `cargo test --workspace` green on CI.
- Distributed E2E tests: ≥ 20 scenarios passing.
- Zero high/critical findings open from review.
- API latency p95 < 50ms for session ops.

Actionable items (sample, priority P0):
1. Complete orchestrator wiring in coordinator crate.
2. Add TLS config to network crate with mTLS option.
3. Write distributed test scenarios for 2- and 3-party.
4. Set up fuzzing for crypto field ops.
5. Publish v0.2.0-alpha with SBOM.

### 4.2 One year (6–12 mo): Design Partners & Performance
**Goal:** 2–3 production design partners; performance within 2× of Zama on benchmark circuits.

Milestones:
- M6 (mo 7–8): Design-partner onboarding playbook; first partner live on testnet-equivalent.
- M7 (mo 8–9): Performance engineering sprint (SIMD, batching, pipelining).
- M8 (mo 9–10): SOC2 Type I readiness assessment; gap remediation.
- M9 (mo 10–11): n-party generalization (4–8 parties) behind feature flag.
- M10 (mo 11–12): v0.3.0 release; commercial licensing draft.

Metrics:
- ≥ 2 design partners running real (non-production) workloads.
- Benchmark: 10× gate throughput improvement vs. v0.2.
- Party count supported: 8.
- Audit: zero critical findings; SOC2 Type I in progress.

### 4.3 Five years (1–5 yr): Platform & Ecosystem
**Goal:** Become a recognized MPC platform with enterprise tier and ecosystem.

Milestones:
- Year 2: GA release (v1.0); commercial licensing + support contracts; first revenue.
- Year 3: Privacy-preserving ML inference product; SDKs (Python, TS).
- Year 4: FedRAMP Moderate / HIPAA-aligned deployment profiles; managed service.
- Year 5: Ecosystem (marketplace of circuits, third-party operators); standardization participation.

Metrics:
- ARR target: $5M–$20M (speculative, depends on GTM).
- Enterprise customers: 20–50.
- Community: 1k+ GitHub stars, 50+ contributors.
- Performance: within 1.3× of best-in-class on standard benchmarks.

### 4.4 Ten years (5–10 yr): Category Leadership
**Goal:** Category-defining privacy infrastructure; potential acquisition or IPO track.

Milestones:
- Year 6–7: Multi-cloud managed MPC; hardware acceleration partnerships.
- Year 8: Regulatory-grade deployments (gov/defense) with formal verification of core crypto.
- Year 9: Industry standard participation; reference implementation status.
- Year 10: Platform becomes default privacy layer for cross-org data collaboration.

Metrics (speculative):
- ARR: $100M+ or strategic acquisition.
- Standardization: at least one Osmiridium-authored spec adopted.
- Formal verification: core crypto crate verified.

---

## 5. Building Plan — Actionable Items

Items are prioritized P0 (critical), P1 (high), P2 (medium), P3 (low) and tagged by timeframe.

### 5.1 P0 — Critical (0–6 months)
1. Complete orchestrator wiring in `crates/coordinator`.
2. Finish distributed test harness in `crates/testing`.
3. Implement TLS-by-default inter-party transport.
4. Add mTLS option for party authentication.
5. External security review (scoped to crypto + network).
6. Remediate all high/critical findings.
7. Publish v0.2.0-alpha with signed artifacts + SBOM.
8. CI: enforce `cargo fmt`, `clippy -D warnings`, tests on PR.

### 5.2 P1 — High (6–12 months)
9. Design-partner onboarding playbook.
10. Performance: SIMD field ops, batched MACs.
11. Network pipelining for multi-round protocols.
12. n-party generalization (4–8) behind feature flag.
13. SOC2 Type I readiness assessment.
14. Commercial licensing draft + pricing model.
15. Python SDK (PyO3) for circuit authoring.
16. Observability: structured tracing, metrics (no telemetry outbound).

### 5.3 P2 — Medium (1–3 years)
17. Privacy-preserving ML inference module.
18. Circuit marketplace / registry.
19. Managed service (hosted coordinator).
20. FedRAMP/HIPAA deployment profiles.
21. Formal verification plan for crypto crate.
22. Multi-language SDKs (TS, Go).
23. Hardware acceleration research (GPU).
24. Academic partnership program.

### 5.4 P3 — Low (3–10 years)
25. Industry standard authorship.
26. Formal verification completion.
27. Multi-cloud managed service GA.
28. Marketplace ecosystem launch.
29. IPO/acquisition readiness.

---

## 6. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Security vulnerability in crypto | Medium | Critical | External audit, fuzzing, formal verification |
| Performance gap vs. incumbents | High | High | Dedicated perf engineering, benchmarks in CI |
| Single-maintainer bus factor | High | High | Contributor program, docs, governance |
| Regulatory fragmentation | Medium | Medium | Legal review per vertical, compliance docs |
| BUSL-1.1 adoption friction | Medium | Medium | Clear commercial terms, community tier |

---

## 7. Metrics & KPIs

- **Engineering:** test pass rate, CI green %, p95 latency, throughput (gates/sec).
- **Security:** open findings by severity, audit cadence.
- **Business:** design partners, ARR, NRR, customer count.
- **Community:** stars, contributors, issues closed, docs coverage.

---

## 8. Governance & Cadence

- Weekly: engineering standup, blocker review.
- Monthly: roadmap review, metrics review.
- Quarterly: strategy review, risk register update, investor update.
- Annually: vision refresh, budget planning.

---

## 9. Assumptions & Speculation Notes

- Market size figures are indicative; no primary research conducted for this document.
- Revenue targets are speculative and depend on GTM execution.
- Competitor capabilities inferred from public sources.
- Party-count and performance targets assume no fundamental protocol change.

---

## 10. Appendix — Source References

- README.md, AGENTS.md (project).
- docs/ (architecture, threat-model, compliance, runbook).
- Public competitor sites (Zama, Partisia, Inpher, Duality).
- GDPR, CCPA/CPRA, SOC2, FedRAMP public frameworks.

*Note: This document is a planning artifact. Actionable items beyond the P0/P1 lists are high-level; a 50,000-item granular backlog would require a dedicated planning engagement and is out of scope for a single generation. The structure above is intended to be expanded into epics/stories in the issue tracker.*
