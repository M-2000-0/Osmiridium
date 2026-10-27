# UI Elements — Premium Minimal Shell

This is the concrete element catalog that should govern future edits to the
dashboard and launch page. It is the shared vocabulary so the product surface
stops feeling like a generic SaaS skin.

## Tone

- Calm, exact, instrument-like.
- Dark tool surface, not gamer neon and not corporate gloss.
- One signal color family; everything else is neutral.
- Mono for exact data; sans for navigation and explanation.

## Core surfaces

### 1. Command bar

A single calm top bar with:
- small mark
- wordmark
- current context
- primary actions only when relevant

Keep it quiet. It is a navigation and status strip, not a billboard.

### 2. Panels

Use panels for focused work:
- session
- participant
- execution
- results
- audit
- keys / settings

Panel style:
- subtle separation, not heavy cards
- clear header with one primary action if needed
- mono for exact values inside the panel
- status line that means something

### 3. Data blocks

Exact data should read as exact:
- session ids
- endpoints
- ports
- hashes
- results
- audit entries

Style them as mono, aligned, and legible. If a value matters, do not shrink it
into decoration.

### 4. Status signals

Use color with meaning:
- running
- completed
- failed
- erased
- warning
- error

Do not spray accent color for decoration. If everything is bright, nothing is.

### 5. Actions

Three kinds only, used consistently:
- primary action: run, create, connect, inspect
- secondary action: edit, copy, export, open
- destructive action: cancel, erase

Destructive actions should be explicit and calm, not dramatic.

### 6. Evidence strip

A short, visible strip of verifiable facts. Example:
- coordinator never sees private inputs
- MAC-verified computation
- Blake3-committed audit log
- zero telemetry by default
- source-available under BUSL-1.1

This is the trust surface. It should be on the page, not hidden.

### 7. Empty states

Empty state should answer:
- what is empty
- what you can do next

No filler illustrations. No forced cheerfulness.

### 8. Error states

Error state should answer:
- what happened
- what to do next

Keep the message terse and actionable.

### 9. Launch page hero

Tighter hierarchy:
1. primary claim
2. one support line
3. limitation lines
4. primary action
5. secondary actions: demo, threat model, protocol

The demo should be front and center, not buried.

### 10. Launch page evidence

Replace filler with a short evidence block and a short protocol/privacy summary.
Keep it tight enough to read in one breath.

## Explicit anti-patterns

- rounded marketing cards with shadows and slogans
- gradient blobs that compete with content
- neon on black for its own sake
- terminal cosplay that hurts legibility
- corporate gloss that erases the difference
- trust claims with no visible evidence

## Practical rule

If a visual choice makes the product feel more prestigious but less like a tool
for verifying computation, cut it.
