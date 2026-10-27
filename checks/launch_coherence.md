# Launch Coherence Check

Run after the public-facing launch-surface pass.

## What was checked

- `docs/positioning.md`
- `docs/api/README.md`
- `docs/RELEASE_ENGINEERING.md`
- `docs/troubleshooting.md`
- `docs/compliance.md`
- `docs/launch/hero-copy.md`
- `docs/ux/UX_DIRECTION.md`
- `checks/release_blocker_coherence.md`

## Coherence target

README, positioning, hero copy, trust pack, VDP, troubleshooting, compliance, and
release engineering should all tell the same story about:

- transport default posture
- telemetry
- audit posture
- erasure
- license

## What changed this pass

- Positioning was rewritten so coherence is the spine, not a side note.
- A compact API docs index was added at `docs/api/README.md`.
- Release engineering now explicitly points at the blocker set and public-facing docs.
- Troubleshooting now references the current public-facing docs and blocker docs.
- Compliance now references the current blocker set and public-facing docs.
- Hero copy now includes a coherence linkage list.
- UX direction was added to anchor the dashboard/console as the product face.

## Remaining coherence notes

- README, positioning, and hero copy now reference the same core public-facing docs.
- Trust pack and VDP still reference BUSL terms and the audit posture.
- Dashboard/launch-page.html still needs a coherence pass to match the same doc set.
- The dashboard live panel is strong, but the surrounding copy should still match the
  same transport/telemetry/audit/erasure/license story.

## Open coherence gaps

- Dashboard page copy and links should be aligned to the same public-facing doc set.
- Final wording for the public surface is still a decision, not a build problem.
