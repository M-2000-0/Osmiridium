#!/usr/bin/env python3
"""
Osmiridium Launch Readiness — Task Generator
============================================

Generates the full launch-readiness task register for the Osmiridium SMPC
platform as:

  tasks.csv   — canonical tracker (import into Excel / Notion / Jira / Linear)
  tasks.js    — same data as a JS array for launch/dashboard.html

Design principles
-----------------
1. NO ASSUMED COMPLETION. Every task ships with status "Not started". The
   register records what *must* be done, never what *was* done.
2. NO VAGUE TASKS. Each task is a concrete, verifiable check with an
   acceptance criterion. Large matrices (protocol tests, benchmarks,
   failure injection, browser coverage) multiply *real* dimensions —
   op × parties × circuit size × adversary × network profile — so every
   row is a distinct job, not filler.
3. NO DUPLICATION OF EXISTING EFFORT. Where LAUNCH_READINESS.md or
   LAUNCH_3000.md already track an area, each generated task carries a
   `source_ref` pointing at the canonical section. This register is the
   *execution layer*: it adds the tracking mechanism (status, owner,
   phase, effort) plus the coverage those documents don't contain
   (interaction matrices, localization, GTM, support, accessibility,
   compliance evidence).
4. DETERMINISTIC. No randomness: re-running the generator reproduces the
   identical register, so task IDs stay stable across regenerations.

Scope note: Osmiridium contains no ML/LLM components, so no model-training
tasks exist here. "Databases" maps to session persistence (OSMOSMPC_DATA_DIR),
the Blake3-committed audit log, and the Prometheus/observability backends —
covered in the Coordinator/Persistence and Observability categories.

Usage:  python3 generate_tasks.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, OrderedDict
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

FIELDS = [
    "id", "category", "subcategory", "title", "description",
    "priority", "phase", "owner_role", "effort_hours", "status",
    "acceptance_criteria", "depends_on", "source_ref",
]

P0, P1, P2, P3 = "P0", "P1", "P2", "P3"
PH0 = "Phase 0 — Pre-audit hardening"
PH1 = "Phase 1 — Private beta"
PH2 = "Phase 2 — Launch week"
PH3 = "Phase 3 — Post-launch (30d)"

TASKS: "list[OrderedDict]" = []
_seen_titles: set = set()


def add(category, subcategory, title, description, priority, phase,
        owner_role, effort_hours, acceptance, depends_on="", source_ref=""):
    _seen_titles.add(title)
    TASKS.append(OrderedDict(
        id=f"T{len(TASKS) + 1:05d}",
        category=category,
        subcategory=subcategory,
        title=title,
        description=description,
        priority=priority,
        phase=phase,
        owner_role=owner_role,
        effort_hours=effort_hours,
        status="Not started",
        acceptance_criteria=acceptance,
        depends_on=depends_on,
        source_ref=source_ref,
    ))


# ---------------------------------------------------------------------------
# Shared dimension vocabularies (repo-derived where possible)
# ---------------------------------------------------------------------------

CRATES = ["osmiridium-crypto", "osmiridium-protocol", "osmiridium-network",
          "osmiridium-coordinator", "osmiridium-api", "osmiridium-cli",
          "osmiridium-fhe", "osmiridium-testing"]

REST_ENDPOINTS = [
    ("GET", "/health", "Health check (no auth)"),
    ("GET", "/metrics", "Prometheus metrics (auth-exempt — firewall)"),
    ("POST", "/sessions", "Create a computation session"),
    ("GET", "/sessions/:id", "Session status"),
    ("DELETE", "/sessions/:id", "Erasure (GDPR/CCPA right to erasure)"),
    ("POST", "/sessions/:id/participants", "Register a participant"),
    ("POST", "/sessions/:id/execute", "Execute the session"),
    ("GET", "/sessions/:id/results", "Fetch computation results"),
    ("POST", "/sessions/:id/cancel", "Cancel a running session"),
]

GRPC_METHODS = ["CreateSession", "GetSession", "AddParticipant",
                "ExecuteSession", "GetResults", "CancelSession"]

API_PROPERTIES = [
    "auth enforcement", "rate limiting per IP", "1 MiB body cap",
    "input validation", "error shape consistency", "OpenAPI spec sync",
    "audit-log entry written", "metrics counter increment",
    "idempotent retry behaviour", "timeout handling",
    "correct HTTP status codes", "no secret material in logs",
]

API_EDGE_CASES = [
    "missing x-api-key header", "malformed JSON body",
    "unknown session id (404)", "session in wrong state (409)",
    "negative party_id", "oversized body (413)",
]

PROTOCOL_OPS = ["add", "mul", "scalar_mul", "reveal", "beaver_triple_consume",
                "multi_mul", "commit", "equality_check"]
PROTOCOL_PARTIES = [2, 3, 4, 5, 7, 10, 12]
PROTOCOL_SIZES = [10, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 50000]
ADVERSARIAL = [
    ("honest", "all parties follow the protocol"),
    ("tamper_share", "one party alters an additive share mid-computation"),
    ("tamper_mac", "one party alters its MAC share"),
    ("replay_msg", "one party replays a stale authenticated message"),
    ("drop_msg", "one party withholds a required message"),
    ("reorder_msg", "one party reorders messages within a phase"),
    ("byzantine_input", "one party submits inconsistent shared input"),
    ("coord_tamper", "coordinator corrupts an in-flight message"),
    ("collusion_2", "two colluding parties pool their shares"),
    ("timing_skew", "one party injects extreme message-timing skew"),
]
NETWORK_PROFILES = [
    ("localhost", "0 ms RTT, 0% loss"),
    ("lan_1ms", "1 ms RTT, 0% loss"),
    ("wan_50ms", "50 ms RTT, 0% loss"),
    ("wan_150ms", "150 ms RTT, 0% loss"),
    ("wan_300ms_sat", "300 ms RTT, 0% loss"),
    ("loss_1pct", "1 ms RTT, 1% packet loss"),
    ("loss_5pct", "1 ms RTT, 5% packet loss"),
    ("jitter_30ms", "1–30 ms random jitter"),
]

BENCHMARK_PARTIES = [2, 3, 5, 7, 10]
BENCHMARK_SIZES = [10, 100, 500, 1000, 5000, 10000, 25000, 50000, 100000]
BENCHMARK_NETS = ["localhost", "lan_1ms", "wan_50ms", "wan_150ms"]
BENCH_METRICS = ["offline_ms", "online_ms", "total_ms", "peak_rss_mb",
                 "bytes_sent", "triples_generated"]
BENCH_REPEATS = [1, 2, 3]

FAULT_TYPES = [
    ("coord_crash", "kill coordinator process mid-session"),
    ("coord_oom", "exhaust coordinator memory during persistence"),
    ("party_crash", "kill one party mid-online-phase"),
    ("party_oom", "exhaust memory on one party"),
    ("net_partition", "full network partition between two parties"),
    ("dns_failure", "DNS resolution failure on participant endpoint"),
    ("port_conflict", "listen port already occupied at startup"),
    ("disk_full", "OSMOSMPC_DATA_DIR volume full during session write"),
    ("cert_expired", "expired TLS certificate presented"),
    ("clock_skew", "±120 s clock skew between parties"),
    ("rate_limit_trip", "sustained request flood triggers rate limiter"),
    ("malformed_json", "malformed JSON to REST endpoint"),
    ("oversized_body", "request body beyond 1 MiB cap"),
    ("slow_loris", "slow-drip connections exhausting accept loop"),
    ("api_key_leak_attempt", "revoked key reused after rotation"),
    ("tls_fp_mismatch", "TLS fingerprint not in pinned list"),
    ("grpc_port_zero", "gRPC disabled via --grpc-port 0"),
    ("partial_write", "truncated session file on restore"),
    ("unicode_flood", "non-UTF8 / unicode edge payloads"),
    ("huge_party_id", "party_id near integer boundary"),
    ("dup_execute", "double POST /execute race"),
    ("restore_corrupt", "startup restore of corrupt persisted JSON"),
    ("metric_flood", "label-cardinality explosion in metrics"),
    ("version_skew", "mixed-version parties in one session"),
]
FAULT_COMPONENTS = ["coordinator", "api_rest", "api_grpc", "cli",
                    "network_tcp", "network_memory", "crypto", "protocol",
                    "persistence", "dashboard", "metrics", "logging"]
FAULT_PHASES = ["setup", "offline", "online", "verify", "persist", "teardown"]

BROWSERS = ["chrome", "firefox", "safari", "edge", "brave", "samsung_internet"]
DASH_OS = ["windows11", "macos", "ubuntu", "ios", "android"]
VIEWPORTS = ["360x640", "768x1024", "1280x800", "1920x1080", "3440x1440"]
DASH_PAGES = ["console_index", "launch_page"]
DASH_INTERACTIONS = [
    "create_session", "register_participant", "run_3party_demo",
    "view_results_table", "live_chart_render", "api_key_field_edit",
    "endpoint_field_edit", "error_state_display", "keyboard_navigation",
    "offline_reload_persistence", "session_cancel_flow", "dark_theme_toggle",
]

WCAG_CRITERIA = [
    "1.1.1 Non-text Content", "1.3.1 Info and Relationships",
    "1.4.3 Contrast (Minimum)", "1.4.11 Non-text Contrast",
    "2.1.1 Keyboard", "2.1.2 No Keyboard Trap",
    "2.4.1 Bypass Blocks", "2.4.3 Focus Order",
    "2.4.7 Focus Visible", "2.4.11 Focus Not Obscured (AA, 2.2)",
    "2.5.8 Target Size (Minimum, 2.2)", "3.1.1 Language of Page",
    "3.2.2 On Input", "3.2.6 Consistent Help (2.2)",
    "3.3.1 Error Identification", "3.3.2 Labels or Instructions",
    "3.3.3 Error Suggestion", "3.3.7 Redundant Entry (2.2)",
    "3.3.8 Accessible Authentication (2.2)", "4.1.2 Name, Role, Value",
    "4.1.3 Status Messages",
]
A11Y_MODES = ["keyboard_only", "screen_reader", "zoom_200pct"]
A11Y_PAGES = ["console_index", "launch_page", "docs_index"]

LOCALES = ["de-DE", "fr-FR", "es-ES", "ja-JP", "zh-CN", "pt-BR",
           "it-IT", "nl-NL", "pl-PL", "ko-KR", "sv-SE", "tr-TR"]
LOCALE_UNITS = [
    ("console_strings", 40, "console UI string"),
    ("launch_page_copy", 20, "landing/launch page string"),
    ("cli_help", 10, "CLI --help string"),
    ("error_messages", 10, "API error message"),
    ("docs_pages", 10, "docs page"),
]

DOCS_PAGES = [
    "README.md", "DEPLOYMENT.md", "SECURITY.md", "CHANGELOG.md",
    "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "RELEASE_PROCESS.md",
    "docs/positioning.md", "docs/runbook.md", "docs/faq.md",
    "docs/glossary.md", "docs/operations.md", "docs/troubleshooting.md",
    "docs/compliance.md", "docs/deployment-verification.md",
    "docs/design/architecture.md", "docs/design/threat-model.md",
    "docs/api/README.md", "docs/api/openapi.yaml",
    "docs/protocol-specs/overview.md", "docs/protocol-specs/spdz.md",
    "docs/protocol-specs/fhe.md", "DESIGN.md", "AGENTS.md", "LICENSE",
]
DOC_AUDIENCES = ["developer", "operator", "security_auditor", "business_buyer"]
DOC_CHECKS = [
    "accuracy against current code", "completeness for audience",
    "code sample executes successfully", "internal links resolve",
    "terminology matches glossary", "version numbers current",
]

FRAMEWORK_CONTROLS = {
    "SOC2": [
        "CC1.4 control environment integrity", "CC1.5 accountability",
        "CC2.1 security information exchange", "CC2.2 external communication",
        "CC3.1 objectives definition", "CC4.1 monitoring programme",
        "CC5.1 control selection", "CC5.2 technology general controls",
        "CC6.1 logical access security", "CC6.6 least privilege",
        "CC6.7 remote access", "CC6.8 authentication",
        "CC7.1 detection of changes", "CC7.2 monitoring anomalies",
        "CC7.4 incident response", "CC7.5 recovery from incidents",
        "CC8.1 change management", "CC9.1 risk mitigation",
        "CC9.2 vendor and business partner risk",
        "A1.2 capacity management", "A1.3 environmental protections",
        "C1.1 retention policy", "C2.1 disposal policy",
        "PI1.1 input completeness", "PI2.1 output completeness",
    ],
    "ISO27001": [
        "A.5.1 policies for information security", "A.5.7 threat intelligence",
        "A.5.9 inventory of information assets", "A.5.10 acceptable use",
        "A.5.15 access control", "A.5.16 identity management",
        "A.5.17 authentication information", "A.5.19 information security in supplier relationships",
        "A.5.23 information security for use of cloud services",
        "A.5.24 incident management planning", "A.5.26 incident response",
        "A.5.29 information security during disruption",
        "A.5.31 legal and regulatory requirements", "A.5.34 privacy and PII protection",
        "A.5.36 compliance with policies", "A.5.37 documented operating procedures",
        "A.6.1 screening", "A.6.3 information security education and training",
        "A.7.1 physical security perimeters", "A.7.4 physical security monitoring",
        "A.8.1 user endpoint devices", "A.8.2 privileged access rights",
        "A.8.3 information access restriction", "A.8.5 secure authentication",
        "A.8.9 configuration management", "A.8.10 information deletion",
        "A.8.11 data masking", "A.8.12 data leakage prevention",
        "A.8.15 logging", "A.8.16 monitoring activities",
        "A.8.24 use of cryptography", "A.8.25 secure development life cycle",
        "A.8.26 application security requirements", "A.8.27 secure system architecture",
        "A.8.28 secure coding", "A.8.32 change management",
        "A.8.33 test information", "A.8.34 protection of systems during audit testing",
    ],
    "GDPR": [
        "Art.5 data-minimisation mapping", "Art.6 lawfulness of processing",
        "Art.13 privacy notice content", "Art.15 access-request procedure",
        "Art.16 rectification procedure", "Art.17 erasure procedure (DELETE /sessions/:id)",
        "Art.20 data portability (open JSON export)", "Art.22 no automated decisions",
        "Art.25 data protection by design", "Art.28 processor/sub-processor list",
        "Art.30 records of processing", "Art.32 security of processing",
        "Art.33 breach-notification procedure", "Art.35 DPIA for platform",
    ],
    "CCPA_CPA": [
        "Right to know — request channel", "Right to delete — request channel",
        "'Do not sell or share' honoured", "Notice at collection published",
        "Service-provider contract terms", "Non-discrimination policy",
        "Verification of requester identity", "Response within 45 days",
        "Employee training on privacy requests", "Annual complaint metric",
    ],
    "EXPORT_AND_MISC": [
        "BN254 export-control classification memo", "Restricted-jurisdiction guidance page",
        "BUSL commercial-use FAQ for buyers", "Trademark search + filing status",
        "Domain portfolio (primary + typosquats)", "Open-source attribution bundle",
    ],
}
EVIDENCE_TYPES = ["design_note", "implemented_control", "evidence_artifact"]

DEPLOY_STACKS = ["docker_compose", "kubernetes", "terraform"]
DEPLOY_ENVS = ["local", "staging", "prod_dryrun", "airgapped"]
DEPLOY_CHECKS = [
    "manifest renders without error", "secret refs never inline values",
    "resource limits set", "read-only rootfs where possible",
    "health probes wired", "graceful shutdown honoured",
    "network policy restricts egress", "persistence volume attached",
    "restore procedure tested", "rollback rehearsed",
    "version pinned (no :latest)", "logs ship to chosen backend",
    "TLS enabled by default", "metrics endpoint firewalled",
    "backup schedule configured", "documentation updated",
]

GTM_CHANNELS = [
    ("hacker_news", "Show HN post", P1),
    ("reddit_mpc", "r/MPC + r/privacy engineering posts", P2),
    ("reddit_selfhosted", "r/selfhosted + r/rust post", P2),
    ("producthunt", "Product Hunt launch", P2),
    ("twitter_x", "launch thread + demo clips", P1),
    ("linkedin", "security-engineering article", P2),
    ("devto", "technical deep-dive article", P2),
    ("youtube", "60s verified-demo video", P1),
    ("conference_cfp", "CFP submissions (3 events)", P2),
    ("podcast", "guest pitches (5 shows)", P3),
    ("newsletter", "privacy/security newsletter placements", P2),
    ("github_discussions", "community Q&A launch thread", P1),
]
GTM_ASSETS = [
    "launch announcement post", "demo video script",
    "benchmark report", "security whitepaper excerpt",
    "landing page hero copy (per positioning.md)", "honesty/limitations page",
    "quickstart (60-second verify)", "tweet/thread draft set",
    "press kit + logo pack", "FAQ for buyers",
]
GTM_STAGES = ["draft", "review", "publish", "amplify", "measure", "iterate"]

SUPPORT_SCENARIOS = [
    "session stuck in Running state", "MAC verification failure reported",
    "TLS fingerprint mismatch on connect", "API key rotation question",
    "erasure request (GDPR) walkthrough", "results endpoint returns 404",
    "metrics endpoint exposed publicly (incident)", "rate limit hit during demo",
    "restore from backup fails", "version skew between parties",
    "slow performance on high-latency link", "dashboard not rendering charts",
    "offline/air-gap deployment question", "BUSL commercial licensing question",
    "SOC2 evidence request from prospect", "pen-test report request",
    "coordinator OOM during large session", "port conflict on startup",
    "cert directory permission error", "gRPC disabled unexpectedly",
    "duplicate session created (retry)", "cancel returns 409",
    "participant endpoint unreachable", "clock skew warnings",
    "unicode payload rejection", "oversized circuit rejected",
    "docker compose build failure", "k8s probe misconfiguration",
    "terraform plan shows secret change", "upgrade from previous version",
]
SUPPORT_STEPS = ["detect_and_classify", "triage_owner_assign", "draft_response_macro",
                 "resolve_or_escalate", "log_in_knowledge_base"]

RELEASE_WORKFLOWS = ["ci.yml", "bench.yml", "deploy.yml", "release.yml"]
RELEASE_CHECKS = [
    "build matrix green", "fmt + clippy -D warnings green",
    "workspace tests green", "cargo deny clean", "cargo audit clean",
    "release artifact signed", "SBOM generated", "changelog entry present",
    "git tag matches Cargo.toml version", "rollback path documented",
    "build cache warm", "artifacts uploaded to registry",
]
RELEASE_TARGETS = [
    "x86_64-unknown-linux-gnu", "aarch64-apple-darwin",
    "x86_64-pc-windows-msvc", "x86_64-unknown-linux-musl",
    "aarch64-unknown-linux-gnu",
]

THREAT_CLASSES = [
    "spoofing", "tampering", "repudiation", "information_disclosure",
    "denial_of_service", "elevation_of_privilege", "side_channel",
    "supply_chain",
]
THREAT_ACTIONS = ["threat_model_updated", "control_implemented", "test_written"]

CONFIG_VARS = [
    ("OSMOSMPC_LISTEN_ADDR", "0.0.0.0"), ("OSMOSMPC_LISTEN_PORT", "9000"),
    ("OSMOSMPC_NUM_PARTIES", "3"), ("OSMOSMPC_PARTY_ID", "0"),
    ("OSMOSMPC_TLS_ENABLED", "false"), ("OSMOSMPC_CERT_DIR", "./data/certs"),
    ("OSMOSMPC_SECURITY_BITS", "128"), ("OSMOSMPC_API_PORT", "8080"),
    ("OSMOSMPC_API_KEY", "changeme"), ("OSMOSMPC_DATA_DIR", "—"),
    ("OSMOSMPC_LOG_FORMAT", "text"), ("OSMOSMPC_API_KEY (rotation)", "n/a"),
]
CONFIG_CHECKS = [
    "documented in README table", "default value verified",
    "invalid value fails fast with clear error", "secret value never logged",
    "docker-compose wiring present", "k8s manifest wiring present",
    "terraform variable exposed", "example config file updated",
    "runbook entry exists", "unit test covers override",
]

CRATE_CHECKS = [
    "unit tests present and passing", "proptest properties defined",
    "public API documented (rustdoc)", "no unwrap() on production paths",
    "thiserror error enum used", "secrets zeroized on drop",
    "constant-time comparison for secrets", "clippy -D warnings clean",
    "no unsafe without justification comment", "fuzz target registered",
    "benchmark exists", "cargo deny licenses clean",
    "no telemetry/egress dependencies", "input size limits enforced",
    "panic paths audited", "concurrency invariants documented",
    "error messages actionable", "feature flags documented",
    "MSRV verified (1.97)", "cross-platform compile checked",
    "async cancellation safety verified", "resource cleanup on drop tested",
    "audit-log hooks present", "CHANGELOG entry drafted",
    "ownership/aliasing reviewed (Arc/Mutex)", "integration with coordinator tested",
    "serialization format versioned", "no blocking calls on async paths",
    "backpressure behaviour defined", "startup/restore path tested",
]

CLI_COMMANDS = ["test", "keygen", "execute", "verify", "bench", "config"]
CLI_SHELLS = ["bash", "zsh", "powershell", "cmd"]
CLI_PLATFORMS = ["windows11", "macos_arm", "macos_intel", "ubuntu", "alpine"]
CLI_CHECKS = [
    "--help text accurate", "exit code 0 on success", "non-zero exit on failure",
    "env override respected", "--json output parses", "error message actionable",
    "SIGINT handled gracefully", "output pipe-safe (no ANSI when piped)",
]

SMOKE_ENVS = ["local", "docker_compose", "kubernetes", "airgapped"]
SMOKE_SCENARIOS = [
    "3-party demo via CLI", "REST session lifecycle", "gRPC session lifecycle",
    "dashboard Run-demo button", "session persistence + restore",
    "TLS-enabled inter-party", "erasure endpoint flow", "cancel flow",
    "bench command", "metrics scrape",
]
SMOKE_ASSERTIONS = [
    "per-party outputs end with success marker", "MACs verified",
    "audit entry written", "latency within budget", "no external egress observed",
]

BENCH_COMPONENTS = [
    ("coordinator", "session throughput"), ("api_rest", "req/s under load"),
    ("api_grpc", "req/s under load"), ("network_tcp", "MB/s streaming"),
    ("crypto", "field-op ns/op"), ("protocol", "circuit gates/s"),
    ("persistence", "session write latency"), ("dashboard", "render under 1k points"),
    ("metrics", "scrape overhead"), ("logging", "lines/s under flood"),
]
BENCH_BUDGETS = [
    ("p95_latency_ms", 250), ("max_rss_mb", 512), ("startup_seconds", 10),
    ("restore_seconds", 5), ("metric_series_cap", 5000), ("log_line_cap_per_sec", 2000),
]

# ---------------------------------------------------------------------------
# 1. CURATED HIGH-VALUE TASKS (hand-written, no assumed completion)
# ---------------------------------------------------------------------------

def curated():
    C = "Release Blockers"
    add(C, "Security posture", "Commission independent protocol/security audit",
        "The README states v0.1.0-alpha is not audited. Engage a reputable "
        "audit firm (e.g., a shop experienced with SPDZ/MPC implementations) "
        "for a full review of crypto, protocol, and network crates before any "
        "production claims.", P0, PH0, "Cryptography Lead", 120,
        "Signed audit report received; all findings triaged with remediation "
        "dates; summary published in security docs.", source_ref="LAUNCH_READINESS.md §0, §8")
    add(C, "Transport security", "Decide TLS default posture for v0.2",
        "Plaintext inter-party transport is the default today. Decide and "
        "document whether v0.2 flips TLS to opt-out (on by default) or keeps "
        "opt-in with stronger warnings; implement the decision end-to-end "
        "(README, CLI banner, dashboard warning indicator).", P0, PH0,
        "Cryptography Lead", 16,
        "ADR merged; README + CLI + dashboard reflect the chosen default; "
        "tests updated.", source_ref="README 'What this is not'")
    add(C, "Metrics security", "Close the /metrics auth-exemption foot-gun",
        "/metrics is auth-exempt by Prometheus convention but publicly "
        "exposed it leaks session/participant cardinality. Add an explicit "
        "bind-address guard, a startup warning when bound to 0.0.0.0 without "
        "firewall hints, and document the recommendation to scrape internally.",
        P0, PH0, "API/Backend Engineer", 12,
        "Warning emitted on risky binds; docs updated; integration test "
        "asserts warning.", source_ref="README 'What this is not'")
    add(C, "API completeness", "Expose per-party custom inputs via REST",
        "Custom per-party inputs currently flow only through "
        "execute_distributed/CLI. Add a REST path (or documented multipart "
        "flow) so API-only deployments can run real circuits, closing the gap "
        "between the API summary and actual capability.", P0, PH0,
        "API/Backend Engineer", 40,
        "REST-only session with custom inputs executes; OpenAPI updated; "
        "tests added.", source_ref="README 'What this is not'")
    add(C, "Licensing", "Publish BUSL commercial-license terms page",
        "Positioning law #2 says make exit and licensing honest. Write the "
        "commercial-license terms page: what counts as commercial use, "
        "pricing contact path, what licensees receive, and how the BUSL "
        "change-date works.", P0, PH0, "Founder / PM", 16,
        "Terms page live; linked from README + LICENSE; reviewed by counsel.",
        source_ref="docs/positioning.md, docs/compliance.md")
    add(C, "Landing page", "Rewrite launch-page.html hero per positioning.md",
        "Hero must lead with the falsifiable privacy claim ('Compute together. "
        "Trust no one. Not even us.'), numbers over adjectives (test count, "
        "Blake3 commitment, zero telemetry, offline console), the dashboard as "
        "hero visual, and an honest-limitations block. Ban list: seamless, "
        "effortless, revolutionary, game-changing.", P1, PH0,
        "Design/UX", 24,
        "Copy review passes the anti-vibe-coded checklist; Lighthouse AA; "
        "dashboard screenshot embedded.", source_ref="docs/positioning.md, DESIGN.md")
    add(C, "Disclosure", "Stand up the vulnerability-disclosure programme",
        "SECURITY.md exists; operationalise it: private reporting channel, "
        "SLA for first response (72 h), triage rota, safe-harbour statement, "
        "and a published hall-of-fame. Test the flow with a seeded dummy report.",
        P1, PH0, "Security / Compliance", 12,
        "End-to-end dummy report processed within SLA; page live.",
        source_ref="SECURITY.md")
    add(C, "Status page", "Publish a public status page before beta",
        "Beta users need an uptime source that is not Twitter. Configure a "
        "status page (status.osmiridium.example) with coordinator/API/"
        "dashboard components and an internal health-check source "
        "(/health + synthetic 3-party session).", P1, PH1,
        "SRE / Infra", 8,
        "Status page live; automated check runs every 5 min; incident "
        "template tested.", source_ref="LAUNCH_READINESS.md §18")
    add(C, "Trust artefacts", "Assemble the buyer trust pack",
        "Security buyers ask the same five things. Assemble one downloadable "
        "pack: threat model summary, audit status letter, data-flow diagram "
        "(what the coordinator sees: nothing), retention/erasure behaviour, "
        "and license summary.", P1, PH1, "Security / Compliance", 16,
        "Trust pack PDF/page live; referenced from landing page.",
        source_ref="docs/design/threat-model.md, docs/compliance.md")
    add(C, "Egress guarantee", "Build the zero-telemetry CI proof",
        "README promises 'cargo tree + your favourite network tap'. Automate "
        "it: CI job runs the full test suite under a network-namespace with "
        "deny-all egress and fails on any outbound attempt; artifact is the "
        "'zero calls home' badge users can verify.", P0, PH0,
        "SRE / Infra", 24,
        "CI job green on every PR; badge published; procedure documented.",
        source_ref="README 'Verify'")
    add(C, "Benchmarks", "Publish the v0.1 benchmark report",
        "Run the benchmark matrix (see Performance category), pick honest "
        "representative numbers, and publish a report with methodology so "
        "numbers are reproducible. Marketing must not invent numbers the "
        "benchmark family doesn't produce.", P1, PH1,
        "Protocol Engineer", 24,
        "Report published with raw-data link and reproduction steps.",
        source_ref="LAUNCH_READINESS.md §15")

    C = "Go-to-Market"
    add(C, "Positioning", "Lock the one-line protocol story",
        "Per positioning law #3, decide FOR the user: 'SPDZ-family, malicious "
        "security, MAC-verified'. Strip the SPDZ-vs-FHE-vs-TEE config-matrix "
        "language from all launch surfaces; keep FHE as 'experimental add-on'.",
        P1, PH0, "Founder / PM", 8,
        "One-line story appears identically on landing, README, HN post, "
        "and docs index.", source_ref="docs/positioning.md")
    add(C, "Audience", "Define the first three design partners",
        "Name three realistic design partners (privacy-conscious fintech "
        "analytics, healthcare data collaboration, ad-measurement without "
        "data sharing) and secure one meeting each before launch week.",
        P1, PH1, "Founder / PM", 24,
        "3 meetings booked; 1 design-partner agreement in draft.",
        source_ref="LAUNCH_READINESS.md §19")
    add(C, "Pricing", "Publish pricing (or honest 'contact us' structure)",
        "Nothing reads more alpha than missing pricing. Either publish tiers "
        "(self-hosted free under BUSL / commercial license / support retainer) "
        "or an honest page explaining why it's conversation-based.", P1, PH1,
        "Founder / PM", 12,
        "Pricing page live; linked from landing page and FAQ.",
        source_ref="docs/faq.md")

    C = "Compliance & Legal"
    add(C, "Privacy", "Publish privacy policy for web properties",
        "Landing page, docs site, and status page process visitor data "
        "(logs, analytics-free by policy). Publish a privacy policy that "
        "matches the zero-telemetry reality and names the (minimal) "
        "processors involved.", P1, PH0, "Security / Compliance", 8,
        "Policy live; zero-analytics claim verified against the network tap "
        "CI job.", source_ref="docs/compliance.md")
    add(C, "GDPR", "Run a live right-to-erasure drill on persisted sessions",
        "Create a persisted session with OSMOSMPC_DATA_DIR set, issue "
        "DELETE /sessions/:id, then verify: memory map cleared, file deleted, "
        "audit metadata retained, 409 while Running, 404-idempotent after. "
        "Record evidence for the GDPR Art.17 file.", P0, PH0,
        "Security / Compliance", 8,
        "Drill report with screenshots/CLI output stored as evidence artefact.",
        source_ref="docs/compliance.md, LAUNCH_READINESS.md §17")

    C = "Operations"
    add(C, "Runbook", "Rehearse the full restore runbook on staging",
        "Use scripts/backup.sh + restore.sh against a staging deployment "
        "with real persisted sessions; time the restore; verify zero session "
        "loss; document the measured RTO in the runbook.", P1, PH1,
        "SRE / Infra", 8,
        "Restore completes within stated RTO; runbook updated with measured "
        "numbers.", source_ref="docs/runbook.md, scripts/backup.sh")
    add(C, "Incident response", "Run a launch-week game-day (coordinator loss)",
        "Simulate coordinator crash during a live demo session plus one "
        "Byzantine-party scenario; exercise detection, communication, and "
        "recovery per runbook; capture action items.", P1, PH1,
        "SRE / Infra", 12,
        "Game-day report filed; action items added to this register.",
        source_ref="LAUNCH_READINESS.md §16")


# ---------------------------------------------------------------------------
# 2. PROTOCOL TEST MATRIX (op × parties × size × adversary × network)
# ---------------------------------------------------------------------------

def protocol_matrix():
    C = "Protocol Correctness"
    for op in PROTOCOL_OPS:
        for parties in PROTOCOL_PARTIES:
            for size in PROTOCOL_SIZES:
                for adv, adv_desc in ADVERSARIAL:
                    for net, net_desc in NETWORK_PROFILES:
                        honest = adv == "honest"
                        sub = f"{op} · {parties}p · {size}"
                        # Priority policy: P0 for canonical adversarial spot-checks
                        # (3 parties, small circuits, localhost); everything else is
                        # regression-suite P1/P2. Keeps the P0 list actionable.
                        spot = (parties == 3 and size in (10, 100, 1000)
                                and net == "localhost")
                        if honest:
                            title = (f"Protocol {op}: {parties} parties, size {size}, "
                                     f"{net} — happy path")
                            desc = (f"Run a {size}-gate {op} circuit with {parties} parties "
                                    f"over {net} ({net_desc}); all honest. Measure result "
                                    f"correctness against the plaintext reference.")
                            acc = ("Session completes; every party output matches the "
                                   "plaintext reference; MACs verify; audit entry written.")
                            pri = P1 if size <= 10000 else P2
                        else:
                            title = (f"Protocol {op}: {parties} parties, size {size}, "
                                     f"{net} — reject {adv}")
                            desc = (f"Run a {size}-gate {op} circuit with {parties} parties "
                                    f"over {net}; adversary performs '{adv}' ({adv_desc}).")
                            acc = ("Tampering is DETECTED (MAC/commitment check fails fast); "
                                   "no result is released to any party; failure is logged "
                                   "with the offending party id; honest parties are notified.")
                            pri = P0 if spot else P1
                        phase = PH0 if (honest and size <= 10000) or (not honest and spot) \
                            else (PH1 if not honest else PH3)
                        add(C, sub, title, desc, pri, phase, "Protocol Engineer", 2,
                            acc, source_ref="LAUNCH_3000.md §2 (CORE PROTOCOL)")


# ---------------------------------------------------------------------------
# 3. BENCHMARK MATRIX
# ---------------------------------------------------------------------------

def benchmark_matrix():
    C = "Performance"
    for parties in BENCHMARK_PARTIES:
        for size in BENCHMARK_SIZES:
            for net in BENCHMARK_NETS:
                for metric in BENCH_METRICS:
                    for rep in BENCH_REPEATS:
                        add(C, f"bench {parties}p",
                            f"Benchmark: {parties}p size {size} {net} — {metric} (rep {rep})",
                            f"Run `bench --size {size}` with {parties} parties over {net}; "
                            f"record {metric} for repeat {rep}; commit raw result to the "
                            f"benchmark dataset.",
                            P1 if size <= 10000 else P2,
                            PH1 if size <= 10000 else PH3,
                            "QA / Release Engineer", 0.5,
                            "Result recorded in benchmark dataset with env metadata; "
                            "regression gate compares against previous run ±10%.",
                            source_ref="LAUNCH_READINESS.md §15")


# ---------------------------------------------------------------------------
# 4. FAILURE-INJECTION MATRIX
# ---------------------------------------------------------------------------

def failure_matrix():
    C = "Reliability"
    for fault, fault_desc in FAULT_TYPES:
        for comp in FAULT_COMPONENTS:
            for phase in FAULT_PHASES:
                add(C, f"fault {fault}",
                    f"Fault injection: {fault} on {comp} during {phase}",
                    f"Inject '{fault}' ({fault_desc}) into the {comp} component while a "
                    f"3-party session is in the {phase} phase.",
                    P0 if fault in ("coord_crash", "party_crash", "net_partition",
                                    "disk_full", "restore_corrupt", "dup_execute",
                                    "malformed_json", "oversized_body") else P1,
                    PH1, "QA / Release Engineer", 1,
                    "System fails SAFE: no partial/wrong result released, clear error "
                    "surfaced, no panic/crash-loop, state recoverable per runbook.",
                    source_ref="LAUNCH_READINESS.md §16")


# ---------------------------------------------------------------------------
# 5. API CONTRACT MATRIX
# ---------------------------------------------------------------------------

def api_matrix():
    C = "REST API"
    for method, path, purpose in REST_ENDPOINTS:
        for prop in API_PROPERTIES:
            for edge in API_EDGE_CASES:
                add(C, path,
                    f"REST {method} {path}: {prop} with {edge}",
                    f"Verify {prop} on {method} {path} ({purpose}) when the request "
                    f"presents '{edge}'.",
                    P0 if prop in ("auth enforcement", "rate limiting per IP",
                                   "1 MiB body cap", "input validation",
                                   "correct HTTP status codes") else P1,
                    PH0, "API/Backend Engineer", 0.5,
                    "Behaviour matches openapi.yaml; correct status code; no secret "
                    "leak in response body or logs.",
                    source_ref="docs/api/openapi.yaml, LAUNCH_3000.md §4")
    C = "gRPC API"
    for m in GRPC_METHODS:
        for prop in API_PROPERTIES:
            for edge in API_EDGE_CASES[:4]:
                add(C, m,
                    f"gRPC {m}: {prop} with {edge}",
                    f"Verify {prop} on gRPC method {m} when the call presents "
                    f"'{edge}'.",
                    P1, PH0, "API/Backend Engineer", 0.5,
                    "Correct gRPC status code (e.g., UNAUTHENTICATED, "
                    "RESOURCE_EXHAUSTED, INVALID_ARGUMENT); documented in proto comments.",
                    source_ref="LAUNCH_3000.md §5")


# ---------------------------------------------------------------------------
# 6. CRATE QUALITY MATRIX
# ---------------------------------------------------------------------------

def crate_matrix():
    C = "Code Quality"
    for crate in CRATES:
        for check in CRATE_CHECKS:
            add(C, crate,
                f"{crate}: {check}",
                f"Audit and enforce '{check}' for the {crate} crate.",
                P0 if check in ("no unwrap() on production paths",
                                "secrets zeroized on drop",
                                "constant-time comparison for secrets",
                                "clippy -D warnings clean") else P1,
                PH0, "Protocol Engineer", 1,
                f"{check} verified by CI check or documented ADR with justification.",
                source_ref="AGENTS.md (mandatory checks)")


# ---------------------------------------------------------------------------
# 7. CLI MATRIX
# ---------------------------------------------------------------------------

def cli_matrix():
    C = "CLI"
    for cmd in CLI_COMMANDS:
        for plat in CLI_PLATFORMS:
            for shell in CLI_SHELLS:
                for check in CLI_CHECKS:
                    add(C, cmd,
                        f"CLI '{cmd}' on {plat}/{shell}: {check}",
                        f"Run `osmiridium-cli {cmd}` on {plat} under {shell} and "
                        f"verify {check}.",
                        P1 if plat in ("windows11", "ubuntu", "macos_arm") else P2,
                        PH1, "QA / Release Engineer", 0.25,
                        "Behaviour matches docs; screenshot/log captured as evidence.",
                        source_ref="LAUNCH_3000.md §6")


# ---------------------------------------------------------------------------
# 8. DASHBOARD INTERACTION MATRIX
# ---------------------------------------------------------------------------

def dashboard_matrix():
    C = "Dashboard & UX"
    for page in DASH_PAGES:
        for browser in BROWSERS:
            for os_name in DASH_OS:
                for viewport in VIEWPORTS:
                    for action in DASH_INTERACTIONS:
                        add(C, page,
                            f"{page}: '{action}' on {browser}/{os_name} @ {viewport}",
                            f"Open {page.replace('_', ' ')} in {browser} on {os_name} at "
                            f"{viewport}; perform '{action.replace('_', ' ')}' and verify "
                            f"correct behaviour and zero external network requests.",
                            P0 if action in ("run_3party_demo", "view_results_table",
                                             "error_state_display") else P1,
                            PH1, "Design/UX", 0.25,
                            "Interaction succeeds; no console errors; no outbound "
                            "requests beyond the configured coordinator endpoint.",
                            source_ref="DESIGN.md, LAUNCH_READINESS.md §21")


# ---------------------------------------------------------------------------
# 9. ACCESSIBILITY MATRIX
# ---------------------------------------------------------------------------

def a11y_matrix():
    C = "Accessibility"
    for page in A11Y_PAGES:
        for crit in WCAG_CRITERIA:
            for mode in A11Y_MODES:
                add(C, page,
                    f"{page}: WCAG {crit} via {mode}",
                    f"Audit {page.replace('_', ' ')} against WCAG criterion '{crit}' "
                    f"using the {mode.replace('_', ' ')} testing mode.",
                    P2, PH2, "Design/UX", 0.5,
                    "Pass, or a filed issue with severity and fix date.",
                    source_ref="LAUNCH_READINESS.md §21")


# ---------------------------------------------------------------------------
# 10. LOCALIZATION MATRIX
# ---------------------------------------------------------------------------

def localization_matrix():
    C = "Localization"
    for locale in LOCALES:
        for unit, n, noun in LOCALE_UNITS:
            for i in range(1, n + 1):
                add(C, locale,
                    f"{locale}: translate/verify {noun} #{i} ({unit})",
                    f"Provide professional translation for {noun} #{i} in the "
                    f"{unit} set ({locale}); verify placeholder integrity and "
                    f"right-to-left/overflow behaviour.",
                    P3, PH3, "Docs & Comms", 0.25,
                    "Translation merged behind locale switch; no string overflow at "
                    "360 px; glossary terms consistent.",
                    source_ref="")


# ---------------------------------------------------------------------------
# 11. DOCUMENTATION QA MATRIX
# ---------------------------------------------------------------------------

def docs_matrix():
    C = "Documentation"
    for page in DOCS_PAGES:
        for audience in DOC_AUDIENCES:
            for check in DOC_CHECKS:
                add(C, page,
                    f"{page} [{audience}]: {check}",
                    f"Review {page} from the {audience.replace('_', ' ')} perspective "
                    f"and verify {check}.",
                    P1, PH0, "Docs & Comms", 0.5,
                    "Checklist item passes or an issue is filed with an owner.",
                    source_ref="LAUNCH_READINESS.md §2")


# ---------------------------------------------------------------------------
# 12. COMPLIANCE EVIDENCE MATRIX
# ---------------------------------------------------------------------------

def compliance_matrix():
    C = "Compliance & Legal"
    for framework, controls in FRAMEWORK_CONTROLS.items():
        for control in controls:
            for etype in EVIDENCE_TYPES:
                add(C, framework,
                    f"{framework}: {control} — {etype}",
                    f"For control '{control}' produce the {etype.replace('_', ' ')}: "
                    f"{'short design justification' if etype == 'design_note' else 'implementation in code/config' if etype == 'implemented_control' else 'stored proof (log, screenshot, report)'}.",
                    P1, PH0, "Security / Compliance", 1,
                    "Artefact linked from the compliance register; reviewed quarterly.",
                    source_ref="docs/compliance.md, docs/design/threat-model.md")


# ---------------------------------------------------------------------------
# 13. DEPLOYMENT VALIDATION MATRIX
# ---------------------------------------------------------------------------

def deploy_matrix():
    C = "Deployment"
    for stack in DEPLOY_STACKS:
        for env in DEPLOY_ENVS:
            for check in DEPLOY_CHECKS:
                add(C, stack,
                    f"{stack} @ {env}: {check}",
                    f"On the {env} environment, deploy via {stack} and verify "
                    f"{check}.",
                    P0 if check in ("health probes wired", "graceful shutdown honoured",
                                    "restore procedure tested", "rollback rehearsed",
                                    "TLS enabled by default",
                                    "metrics endpoint firewalled") else P1,
                    PH1, "SRE / Infra", 0.5,
                    "Verified in the environment; evidence attached to the deploy "
                    "verification doc.",
                    source_ref="DEPLOYMENT.md, docs/deployment-verification.md")


# ---------------------------------------------------------------------------
# 14. CONFIG VALIDATION MATRIX
# ---------------------------------------------------------------------------

def config_matrix():
    C = "Configuration"
    for var, default in CONFIG_VARS:
        for check in CONFIG_CHECKS:
            add(C, var,
                f"{var} (default {default}): {check}",
                f"Verify that '{var}' with default '{default}' satisfies: {check}.",
                P1, PH0, "SRE / Infra", 0.25,
                "Check passes or docs/behaviour is corrected in the same PR.",
                source_ref="README Configuration table")


# ---------------------------------------------------------------------------
# 15. SECURITY REVIEW MATRIX (STRIDE × components)
# ---------------------------------------------------------------------------

def security_matrix():
    C = "Security"
    for comp in FAULT_COMPONENTS:
        for threat in THREAT_CLASSES:
            for action in THREAT_ACTIONS:
                add(C, threat,
                    f"{comp} × {threat}: {action}",
                    f"For component '{comp}', review the {threat} threat class and ensure "
                    f"{action.replace('_', ' ')} is complete.",
                    P0, PH0, "Security / Compliance", 1,
                    "Threat-model section updated with the control and its test.",
                    source_ref="docs/design/threat-model.md")


# ---------------------------------------------------------------------------
# 16. RELEASE ENGINEERING MATRIX
# ---------------------------------------------------------------------------

def release_matrix():
    C = "Release Engineering"
    for wf in RELEASE_WORKFLOWS:
        for check in RELEASE_CHECKS:
            for target in RELEASE_TARGETS:
                add(C, wf,
                    f"{wf}: {check} for {target}",
                    f"Verify '{check}' succeeds for target {target} in workflow {wf}.",
                    P0 if check in ("build matrix green", "workspace tests green",
                                    "release artifact signed") else P1,
                    PH0, "QA / Release Engineer", 0.5,
                    "Workflow green on the target; artifact available from the "
                    "registry.",
                    source_ref=".github/workflows, RELEASE_PROCESS.md")


# ---------------------------------------------------------------------------
# 17. SMOKE MATRIX
# ---------------------------------------------------------------------------

def smoke_matrix():
    C = "Smoke & Verification"
    for env in SMOKE_ENVS:
        for scen in SMOKE_SCENARIOS:
            for assertion in SMOKE_ASSERTIONS:
                add(C, env,
                    f"Smoke[{env}]: {scen} — assert {assertion}",
                    f"In the {env} environment run '{scen}' and assert: {assertion}.",
                    P0, PH1, "QA / Release Engineer", 0.5,
                    "Assertion holds; run captured in the verification log.",
                    source_ref="docs/deployment-verification.md")


# ---------------------------------------------------------------------------
# 18. PERFORMANCE BUDGET MATRIX
# ---------------------------------------------------------------------------

def perf_budget_matrix():
    C = "Performance"
    for comp, metric in BENCH_COMPONENTS:
        for budget, limit in BENCH_BUDGETS:
            add(C, "budgets",
                f"Budget: {comp} {budget} ≤ {limit}",
                f"Define and CI-enforce a {budget} budget (≤ {limit}) for the "
                f"{comp} component ({metric}); record the measured baseline.",
                P2, PH2, "QA / Release Engineer", 1,
                "Budget check runs in CI (bench workflow) and fails on breach.",
                source_ref="LAUNCH_READINESS.md §15")


# ---------------------------------------------------------------------------
# 19. GO-TO-MARKET MATRIX
# ---------------------------------------------------------------------------

def gtm_matrix():
    C = "Go-to-Market"
    for channel, ch_desc, default_pri in GTM_CHANNELS:
        for asset, a_desc in [(a, "") for a in GTM_ASSETS]:
            for stage in GTM_STAGES:
                add(C, channel,
                    f"GTM[{channel}] {asset}: {stage}",
                    f"For the {channel} channel ({ch_desc}) take the '{asset}' "
                    f"through the '{stage}' stage.",
                    default_pri, PH2 if stage in ("publish", "amplify") else PH1,
                    "DevRel / Marketing", 1,
                    "Stage complete with artefact link; positioning.md word-ban "
                    "list respected in review.",
                    source_ref="docs/positioning.md")


# ---------------------------------------------------------------------------
# 20. SUPPORT READINESS MATRIX
# ---------------------------------------------------------------------------

def support_matrix():
    C = "Support & Community"
    for scen in SUPPORT_SCENARIOS:
        for step in SUPPORT_STEPS:
            add(C, "support playbooks",
                f"Support[{scen}]: {step}",
                f"For the scenario '{scen}' build the {step.replace('_', ' ')} "
                f"asset (macro, owner, escalation path, KB article).",
                P1, PH1, "Support & Community", 0.5,
                "Playbook card complete and linked from the runbook; dry-run "
                "executed once.",
                source_ref="docs/runbook.md, docs/troubleshooting.md")


# ---------------------------------------------------------------------------
# Assemble + emit
# ---------------------------------------------------------------------------

def main():
    # Windows consoles default to cp1252; keep output UTF-8-safe.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    curated()
    protocol_matrix()
    benchmark_matrix()
    failure_matrix()
    api_matrix()
    crate_matrix()
    cli_matrix()
    dashboard_matrix()
    a11y_matrix()
    localization_matrix()
    docs_matrix()
    compliance_matrix()
    deploy_matrix()
    config_matrix()
    security_matrix()
    release_matrix()
    smoke_matrix()
    perf_budget_matrix()
    gtm_matrix()
    support_matrix()

    total = len(TASKS)
    if total < 50000:
        print(f"FATAL: only {total} tasks generated (< 50,000).", file=sys.stderr)
        sys.exit(1)

    # CSV (canonical)
    csv_path = OUT_DIR / "tasks.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(TASKS)

    # JS for the dashboard (array-of-arrays keeps the file ~40% smaller)
    js_path = OUT_DIR / "tasks.js"
    cols = FIELDS
    rows = [[t[k] for k in cols] for t in TASKS]
    with js_path.open("w", encoding="utf-8") as f:
        f.write("// GENERATED by generate_tasks.py — do not edit by hand.\n")
        f.write("window.LAUNCH_TASK_COLS = ")
        json.dump(cols, f, ensure_ascii=False)
        f.write(";\nwindow.LAUNCH_TASKS = ")
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    # Summary
    print(f"Generated {total:,} tasks  ->  {csv_path.name} ({csv_path.stat().st_size/1e6:.1f} MB), "
          f"{js_path.name} ({js_path.stat().st_size/1e6:.1f} MB)")
    print("\nBy category:")
    for cat, n in Counter(t["category"] for t in TASKS).most_common():
        print(f"  {n:7,}  {cat}")
    print("\nBy priority:", dict(Counter(t["priority"] for t in TASKS)))
    print("By phase:", dict(Counter(t["phase"] for t in TASKS)))


if __name__ == "__main__":
    main()
