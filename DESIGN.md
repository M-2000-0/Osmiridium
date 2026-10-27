# Osmiridium Console — Design System

Deliberate aesthetic choices for `dashboard/index.html` (v1) and
`dashboard/redesign/index.html` (v2). Read this before restyling anything.
The goal: a terminal-grade ops console with a point of view — not the
default "AI-generated dark dashboard" look.

## Why this file exists

An audit of 1,590 Show HN landing pages (Adrian Krebs, "AI design slop")
found 16 measurable patterns that mark an interface as machine-defaulted.
More than half of shipped pages trigger two or more; the single most common
tell is a permanent dark theme with purple accents, gradients, and
glassmorphism. This console previously shipped four of those tells. The
choices below are our answer: keep the dark ops-console genre, but commit to
a specific, restrained point of view.

## Palette — true black + one bright

| Token | Value | Use |
|---|---|---|
| `--bg` | `#000` | page background — OLED-true black, not near-black |
| `--panel` | `#040507` | card/panel surfaces, flat (no gradient, no blur) — one step above true black, separated by hairline borders rather than brightness |
| `--border` | `rgba(255,255,255,.08)` | hairline panel borders |
| `--border-strong` | `rgba(255,255,255,.16)` | hover/focus borders |
| `--text` | `#eef0f8` | primary text |
| `--text-2` | `#a7adc3` | secondary text — ≥ WCAG AA on `--panel` |
| `--text-3` | `#6d7389` | micro-labels only, never body copy |
| `--accent` | `#2ee6a8` | **the** bright: mint. Brand, primary buttons, active states |
| `--accent-2` | `#3ec6ff` | cyan — secondary data series only |
| `--ok` / `--warn` / `--err` | `#2ee6a8` / `#f7b955` / `#ff6b7a` | status semantics |

Chart series colors (the only place multi-hue is allowed):
`#3ec6ff` cyan, `#f7b955` amber, `#2ee6a8` mint, `#ff6b7a` red — plus
`#22c9a0`, `#4f9dff` as extra slots. **Purple is banned.** `#7c6cff` /
`#8b7bff` are the exact "VibeCode Purple" tells from the audit; do not
reintroduce them in any form.

On mint surfaces (primary buttons, active nav icons, logo mark), text is
`#001a12` — dark-on-bright, not white-on-bright.

## Surfaces — flat, no glass

- **No `backdrop-filter`** anywhere. Frosted panels are an audit CSS-tell and
  cost GPU. Panels are opaque `--panel` on `--bg`.
- **No surface gradients.** `--panel` was a white-gradient; it is now flat.
- **No colored glows.** Decorative `box-shadow: 0 0 Npx rgba(accent)` is
  removed. Shadows only for depth-critical overlays (modals), in black.
- `--grad` remains as a token but is now a flat mint — legacy consumers
  (`pipebar`, `progress`, `fphases`) render flat with no markup changes.
- Sticky header/tabbar sit on `rgba(0,0,0,.86)` — solid ink, not blur.

## Type

- Self-hosted variable fonts in `dashboard/fonts/` (SIL OFL): **Inter
  Variable** (`--sans`, wght 100–900) and **JetBrains Mono Variable**
  (`--mono`, wght 100–800), latin subset, ~88KB total. No font CDN, ever —
  `scripts/check_offline_dashboards.py` fails CI on external references.
- Weights in use: 500 (labels), 600 (emphasis), 700 (headings), 800 (KPIs).
- All-caps micro-labels stay small (`9–11px`, `letter-spacing .1–.18em`) but
  must use `--text-3` or better; body copy is never all-caps.

## Charts (the signature)

Custom SVG, zero chart libraries. One layout primitive — the line/series
panel with hairline grid, gliding latest-value marker, and hover crosshair
with exact value + timestamp tooltip — repeated across throughput, latency,
sparklines, bench bars, and topology. Repeating this primitive *is* the
visual identity; do not introduce a second charting idiom.

## Non-negotiables

1. `--bg` stays `#000`. Near-black (`#05060a`) reads as "dark mode default".
2. One bright accent (mint). New colors must earn a semantic job first.
3. No purple, no gradients on chrome, no glass, no colored glows.
4. Contrast: all text ≥ WCAG AA against its actual background. `--text-3`
   (#6d7389) is the floor and is for labels only.
5. Dashboards remain fully offline: no CDN scripts/fonts/CSS, assets local
   under `dashboard/`, enforced by CI.
6. When in doubt, remove an effect rather than add one.
