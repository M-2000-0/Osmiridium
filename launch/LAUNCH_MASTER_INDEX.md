# Osmiridium Launch Readiness — Master Task Register

**59,640 tasks · 21 categories · 4 phases · 4 priorities · 1 source of truth**

This directory (`launch/`) is the **execution layer** for getting Osmiridium
from v0.1.0-alpha to a defensible production launch. It is machine-generated
where scale is needed and hand-written where judgment is needed.

```
launch/
├── generate_tasks.py    # the generator — single source of truth; edit THIS
├── tasks.csv            # 59,640-row canonical tracker (Excel/Notion/Jira/Linear)
├── tasks.js             # same data as a JS array for the dashboard
├── dashboard.html       # filterable, status-tracking dashboard (works offline)
└── LAUNCH_MASTER_INDEX.md  # this file
```

## How to use it

### 1. Open the dashboard (recommended daily driver)

```bash
cd launch
python -m http.server        # then open http://127.0.0.1:8000/dashboard.html
```

…or just double-click `dashboard.html` (it loads `tasks.js` via a script tag,
so `file://` works — no server required, consistent with the air-gapped
positioning).

The dashboard gives you:
- **Filters**: category, priority, phase, owner role, status, edited-only,
  and full-text search (`/` to focus).
- **Status tracking**: change a row's status (Not started → In progress →
  Blocked → Done → Deferred). Edits persist in `localStorage` — nothing is
  ever assumed complete by the register itself.
- **Progress stats**: total, done, P0 remaining, in-progress, blocked, plus a
  progress bar.
- **Export**: one click produces `tasks_merged.csv` (all 59,640 rows with your
  statuses merged in) — that file is what you share with the team or re-import
  into Jira/Linear/Notion.
- Keyboard: `/` focus search, `e` export, click a row to expand description +
  acceptance criteria + source reference.

### 2. Edit the register itself

All task content lives in `generate_tasks.py`. To add or change tasks:

```bash
# edit the generator (task families, vocabularies, curated blockers)
python generate_tasks.py     # regenerates tasks.csv + tasks.js deterministically
```

IDs are **stable and deterministic** — re-running the generator reproduces the
identical register, so `T03412` always means the same task. New families append
at the end; never renumber.

Status edits live in the dashboard's localStorage (or in your imported copy of
the CSV) — the generator always emits `Not started`. This is deliberate: the
register records what must be done, never assumes what was done.

## Schema (`tasks.csv`)

| Column | Meaning |
|---|---|
| `id` | Stable task ID (`T00001`…) |
| `category` | One of the 21 top-level categories below |
| `subcategory` | Grouping inside the category (often a matrix dimension) |
| `title` | The concrete, verifiable task |
| `description` | How to do it / what to check |
| `priority` | **P0** launch blocker · **P1** required for beta · **P2** required for launch week · **P3** post-launch |
| `phase` | Phase 0 pre-audit · Phase 1 private beta · Phase 2 launch week · Phase 3 post-launch (30d) |
| `owner_role` | The role accountable (Cryptography Lead, SRE / Infra, …) |
| `effort_hours` | Estimated hours per task (matrix rows are small; sum per owner to size a sprint) |
| `status` | Always `Not started` at generation |
| `acceptance_criteria` | What “done” means, verifiable |
| `depends_on` | Optional predecessor task ID |
| `source_ref` | Pointer to the canonical section in `LAUNCH_READINESS.md`, `LAUNCH_3000.md`, or a design doc |

## Prioritization model

**By priority** (what must be true):

| Pri | Count | Meaning |
|---|---:|---|
| P0 | 2,621 | Launch blockers — security, correctness detection, erasure drills, signed releases. **The launch gate is: P0 remaining = 0.** |
| P1 | 53,298 | Required for the private beta — the bulk of the regression matrices. |
| P2 | 2,581 | Required for launch week — extended browser/OS coverage, a11y, perf budgets. |
| P3 | 1,140 | Post-launch 30 days — localization depth, large-circuit benchmarks. |

**By phase** (when):

| Phase | Count | Gate to exit |
|---|---:|---|
| Phase 0 — Pre-audit hardening | 6,962 | Audit engaged, TLS posture decided, zero-egress CI proof green, P0 curated blockers done |
| Phase 1 — Private beta | 49,581 | Smoke matrix green in all 4 envs, failure-injection suite passing, 3 design partners onboarded |
| Phase 2 — Launch week | 489 | Status page live, trust pack published, GTM assets reviewed against positioning.md |
| Phase 3 — Post-launch (30d) | 2,608 | Localization pipeline running, perf budgets enforced in CI |

> **Scope reality check**: this is a register, not a promise that all 59,640
> items are equal-weight. The 44,800-item **Protocol Correctness** family is a
> combinatorial matrix (8 ops × 7 party-counts × 10 circuit sizes × 10
> adversary classes × 8 network profiles) — it is *automation backlog*: your
> job is to encode it as parameterized test generators (proptest strategies /
> a test-matrix runner), **not** to click 44,800 checkboxes. Each matrix row is
> a distinct, verifiable scenario so nothing is silently dropped when you do.
> The dashboard's "edited only" filter helps here: mark the parent automation
> task Done and bulk-export what remains.

## Category map (21 categories, 59,640 tasks)

| Category | Tasks | What it covers |
|---|---:|---|
| Protocol Correctness | 44,800 | op × parties × size × adversary × network matrix — honest paths + tamper-rejection |
| Dashboard & UX | 3,600 | page × browser × OS × viewport × interaction (incl. zero-external-request check) |
| Performance | 3,300 | benchmark matrix (parties × size × network × metric × repeat) + CI-enforced budgets |
| Reliability | 1,728 | fault-injection matrix: 24 fault types × 12 components × 6 protocol phases |
| Localization | 1,080 | 12 locales × console/launch/CLI/error/docs strings |
| CLI | 960 | 6 commands × 5 platforms × 4 shells × 8 behaviour checks |
| Go-to-Market | 723 | 12 channels × 10 assets × 6 stages (draft → iterate) |
| REST API | 648 | 9 endpoints × 12 properties × 6 edge cases against openapi.yaml |
| Documentation | 600 | 25 pages × 4 audiences × 6 quality checks |
| gRPC API | 288 | 6 methods × properties × edge cases |
| Security | 288 | STRIDE × 12 components × (model / control / test) |
| Compliance & Legal | 281 | SOC 2, ISO 27001, GDPR, CCPA/CPA, export + trademark controls × evidence |
| Code Quality | 240 | 8 crates × 30 checks (mirrors AGENTS.md mandatory checks) |
| Release Engineering | 240 | 4 workflows × 12 checks × 5 build targets |
| Smoke & Verification | 200 | 4 environments × 10 scenarios × 5 assertions |
| Deployment | 192 | compose/k8s/terraform × 4 envs × 16 checks |
| Accessibility | 189 | WCAG 2.2 AA criteria × 3 pages × 3 test modes |
| Support & Community | 150 | 30 real support scenarios × 5 playbook steps |
| Configuration | 120 | 12 env vars × 10 validation checks |
| Release Blockers | 11 | **Hand-written curated items** (audit, TLS posture, metrics foot-gun, REST input gap, BUSL terms, hero copy, disclosure program, status page, trust pack, zero-egress CI proof, benchmark report) |
| Operations | 2 | Restore-runbook rehearsal + launch-week game-day |

## How this relates to existing docs (no duplication)

This register **does not replace** the existing documents — it operationalizes
them. Every generated task carries a `source_ref` where a canonical section
exists:

| Existing doc | Role | Register relationship |
|---|---|---|
| `LAUNCH_READINESS.md` | Canonical narrative readiness doc (21 sections) | Referenced by protocol, security, testing, deployment, observability tasks |
| `LAUNCH_3000.md` | Earlier 3,000-item checklist | Superseded *as a tracker* by this register (its content is a subset); kept for history |
| `docs/design/threat-model.md` | Threat model (assets, G-1..G-5) | Source for Security + Compliance evidence tasks |
| `docs/positioning.md` | Copy laws & launch rules | Source for GTM review gates (word-ban list enforced in acceptance criteria) |
| `AGENTS.md` | Mandatory code checks | Encoded as the Code Quality category |
| `docs/compliance.md` | GDPR/BUSL/SOC2 mapping | Source for Compliance & Legal evidence matrix |
| `SECURITY.md` | Disclosure policy | Referenced by the disclosure-programme blocker |

## Suggested workflow for team leads

1. **Weekly triage (15 min)**: open dashboard → filter `P0` + `Not started` →
   assign owner roles in your issue tracker by category.
2. **Sizing**: filter by `owner_role`, export CSV, sum `effort_hours` — that's
   the sprint capacity ask per role.
3. **Automation, not clicking**: for matrix categories (Protocol Correctness,
   Reliability, Performance, Dashboard & UX, CLI), create one parent task per
   subcategory: *“Encode proptest generator for `op × parties × size ×
   adversary × network` matrix (T00012–T44811)”* and mark rows as the
   generator's coverage list.
4. **Launch gate**: the register ships a hard rule — **do not exit Phase 1
   with any P0 remaining**. The dashboard's P0-remaining stat is the gate.
5. **Weekly export**: `tasks_merged.csv` is the shareable snapshot for
   stakeholders; commit it to `launch/snapshots/YYYY-MM-DD.csv` if you want
   history.

## Regeneration & determinism

- `tasks.js` (31 MB) is loaded once by the dashboard; regenerate only after
  editing the generator.
- The generator **fails hard** if the total drops below 50,000 tasks — a
  guardrail against accidentally gutting a family.
- All output is UTF-8; Windows consoles are handled via `reconfigure`.

---
*Generated 2026-10-14 · 59,640 tasks · P0: 2,621 · source of truth:
`generate_tasks.py`*
