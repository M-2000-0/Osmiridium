# Console Shell — Redirection Notes

This is the concrete follow-up for the dashboard/console surface.

## Purpose

The console is the product surface. It should feel like a control panel for
multi-party computation, not like a generic app shell wearing a dark theme.

## What to preserve

- Dark, self-contained, offline-capable base.
- Self-hosted fonts.
- The existing command-center vibe that is already partly there.

## What to tighten

### 1. Brand and top bar

- Keep the mark small and precise.
- Wordmark should be calm, not loud.
- Top bar should say where you are and what is happening, not compete with the
  main content.

### 2. Layout

- Left or top command structure that makes the main workflows obvious:
  sessions, participants, execute, results, audit, settings/keys.
- Main area should be dense enough to work, calm enough to read.
- Avoid lots of rounded marketing cards. Prefer panels, lines, and clear data
  blocks.

### 3. Data presentation

- Use monospace for session IDs, endpoints, ports, hashes, results, and other
  exact values.
- Use clear status semantics: pending, running, completed, failed, erased.
- Show verification state plainly when execution happens.

### 4. Actions

- One primary action per context where possible.
- Destructive actions should be explicit and labeled honestly: cancel, erase.
- No mystery gestures. If something matters, label it.

### 5. Feedback

- When a session runs, the UI should make progress and outcome legible.
- When an action fails, the message should be actionable, not vague.
- When something is verified, let that be visible rather than implied.

### 6. Calm areas

- Trim decorative background noise if it competes with the data.
- If ambient gradients or grids stay, they must be very restrained and must not
  fight the content.
- Empty states should be useful, not decorative: what can I do next?

## Component set to rationalize

- Command bar
- Session list / session panel
- Participant panel
- Run / execute control
- Results panel
- Audit panel
- Status strip
- Key management / settings area
- Help / status / security contact access

## Feel target

- Instrument-like.
- Serious.
- Readable.
- Not sterile, not noisy.
- Not trying to look like a startup growth loop.

## Editing priority

1. Console shell and top bar.
2. Session and results presentation.
3. Audit view as evidence, not afterthought.
4. Empty states and error states.
5. Launch page as the public-facing entry to the same product language.

## Guardrail

If a design choice makes the dashboard look more impressive but less like a tool
for verifying computation, it is the wrong choice.
