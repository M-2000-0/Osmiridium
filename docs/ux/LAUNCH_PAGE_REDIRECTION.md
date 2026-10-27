# Launch Page — Redirection Notes

This is the concrete follow-up to `docs/ux/UX_DIRECTION.md` for the launch
surface specifically.

## Purpose

The launch page is where a visitor decides in a few seconds whether this is a
serious product, a startup noises-maker, or a scam.

Our job is not to impress with decoration. It is to make the claim legible and
the demo impossible to ignore.

## What the current page already does well enough to keep

- Self-contained, offline-capable, no external requests.
- Self-hosted fonts.
- Dark, tool-like base.
- A clear enough first line on the product.

Keep that backbone. The redesign is about restraint, hierarchy, and making the
product itself the center of attention.

## What needs to change

### 1. Hero

- Make the primary claim sharper and more front-loaded.
- Limit the number of competing headlines.
- Let the demo controls or a demo hint appear early, not after a long marketing
  scroll.
- Keep limitation lines visible, not as a tiny footnote.

Suggested hierarchy:
1. Primary claim
2. One supporting line that explains the claim
3. A short limitation line or two
4. Primary action
5. Secondary action: run demo, read threat model, see protocol

### 2. Reduce noise

- Cut anything that does not carry meaning.
- If an illustration does not communicate the product, replace it with the
  product or with nothing.
- If a section repeats the hero in different words, cut it.

### 3. Make verification visible

- If the page talks about “trust no one,” the page should also show what that
  means in concrete terms: shares, MACs, audit log, erasure behavior, license.
- A short evidence strip is better than a promise strip.

Possible evidence strip:
- Coordinator never sees private inputs
- MAC-verified computation
- Blake3-committed audit log
- Zero telemetry by default
- Source-available under BUSL-1.1

### 4. One demo, not many mixed messages

- The launch page should point clearly to one primary experience: the dashboard.
- Avoid trying to say everything. Point to where the real thing lives.

### 5. Copy discipline

- No superlatives.
- No “seamless,” “effortless,” “revolutionary,” “game-changing.”
- Use “verify” as the operative verb where it fits.
- Keep the honest limitations visible: alpha, not audited, erasure limits,
  license posture.

## Structural plan for a cleaner launch page

1. Top bar with mark, wordmark, and minimal status/nav.
2. Hero: claim, one support line, limitation lines, primary CTA.
3. Evidence strip: short, verifiable facts.
4. One demo block: what the dashboard is and how to reach it.
5. Protocol/privacy summary: a few tight lines, not a brochure.
6. License and status note.
7. Footer: minimal, with security contact path.

## Tone

- Calm.
- Precise.
- Slightly austere.
- Not unfriendly, just not eager to please.

## Visual notes

- Keep dark tool surface.
- Keep mono for exact data.
- Keep one accent for signal, not decoration.
- Use spacing and type to create hierarchy instead of heavy cards, shadows, or
  gradient ornament.

## What success looks like

A visitor should understand three things quickly:
1. What this is.
2. Why it is different.
3. Where to verify the claim.

If the page reads like a polished but generic SaaS landing page, we have failed
the direction. If it reads like a serious tool with a clear claim and a real
demo, we are on track.

## First concrete edits

- Rewrite the hero block to the tighter hierarchy above.
- Replace any filler section with an evidence strip.
- Put the demo front and center.
- Move license/status/limitations into visible, honest positions.

This notes file is the redirection plan. The actual launch page edits should
follow it directly.
