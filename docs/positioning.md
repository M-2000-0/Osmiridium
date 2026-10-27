# Osmiridium Positioning

Launch-critical positioning doc. Read before writing any landing-page or launch
copy, and before touching README, the dashboard, the trust pack, or the VDP.

## The one-sentence thesis

Every ecosystem's most-praised trait is Osmiridium's product category. Every
ecosystem's most-hated trait is exactly what MPC removes.

Apple gets applauded for on-device processing and E2E encryption, and condemned
for lock-in and trust-me-centralization. Android gets applauded for freedom and
ownership, and condemned for data collection. Windows gets applauded for power,
and condemned for monetizing the OS.

Osmiridium is cryptographic trust: parties compute together without handing data
to anyone, including us.

Say that. Not "seamless integration."

## The product story

Osmiridium is the multi-party computation platform for people who have been burned
by every ecosystem they joined.

Your data never arrives anywhere. Parties hold additive shares. MACs prove nobody
cheated. The coordinator sees nothing — and neither do we.

Zero telemetry. Source-auditable. Air-gap-ready.

You can leave whenever you want, with everything, in open formats. Defaults are a
kindness; option grids are a defect.

One protocol story: SPDZ-family, malicious security, MAC-verified.

## The three laws of coherence

These are not slogans. They are the rules that keep the public face from sounding
like generic SaaS.

### 1. Privacy claim first, honesty second

Lead with the falsifiable claim. Then show why it is falsifiable.

"Compute together. Trust no one. Not even us."

The reason that line is ours: the coordinator never sees private inputs. It only
ever sees additive shares and MACs.

Put that sentence in the first screen of copy.

Numbers over adjectives where possible: test count, audit-log integrity, telemetry
absence, offline-capable console.

The dashboard is the demo. Screenshot that.

### 2. Make the sensitive defaults obvious

Privacy buyers check defaults before they check features.

Transport: plaintext is the default today. TLS is available. Say that plainly.
See `docs/decisions/001-tls-default.md`.

Telemetry: zero telemetry in the shipped artifact. See
`docs/compliance/zero-telemetry-proof.md`.

License: BUSL-1.1 is source-available, not open-source. Never say "open source."
See `docs/commercial/BUSL_TERMS.md`.

If any surface says one thing and another says something else, the product loses
credibility before anyone runs it.

### 3. Make exit and audit real, not decorative

Apple's lock-in is the most complete in tech. Notion users resent the same gravity
in productivity. The backlash is the opening.

Position Osmiridium as the ecosystem with the open gate.

- Data egress must be trivial: sessions, audit logs, results in open formats.
- Right-to-erasure exists: `DELETE /sessions/:id` removes a session from memory
  and its persisted file. Erasure metadata stays in the Blake3-committed audit log
  because integrity requires it. Backups and SIEM exports rotate per retention
  policy and are out of scope of the endpoint. Say that plainly instead of
  overpromising.
- Port identity is portable. The protocol spec is public.
- The audit posture is honest: alpha, not audited. That is a reasonable buyer
  requirement, not a gotcha.

## Anti-vibe-coded launch checklist

The same users who mock lock-in mock AI-slop aesthetics.

Do not use:

- "seamless," "effortless," "revolutionary," "game-changing."
- stock hero imagery that says nothing.
- claims the product cannot currently back up.
- "open source" for a BUSL-1.1 project.

Do use:

- "verify" as the verb, because MAC verification is the product moment.
- concrete limitation lines, because they build more trust than any feature list.
- the live verification panel, because the numbers should be checkable.

## Copy rules

- Privacy claim first, uptime of the claim second.
- Numbers over adjectives where possible.
- The dashboard is the demo. Screenshot that.
- Honest limitation lines build more trust than any feature list.

## Consistency rules across surfaces

README, positioning, hero copy, dashboard, trust pack, and VDP must all tell the
same story about:

- transport default posture,
- telemetry,
- audit posture,
- erasure,
- license.

If they disagree, fix the weakest one rather than adding more copy.

## One-paragraph positioning statement

Osmiridium is the multi-party computation platform for people who've been burned
by every ecosystem they've joined.

Your data never arrives anywhere: parties hold additive shares, MACs prove nobody
cheated, the coordinator sees nothing — and neither do we.

Zero telemetry, source-auditable, air-gap-ready. You can leave whenever you want,
with everything, in open formats.

Polish like the closed garden, ownership like Linux, and a protocol story short
enough to fit in one line: compute together, trust no one.
