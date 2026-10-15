# Without Refunds — Couchdrop Checkout Note

This file exists to anchor the Couchdrop payment/checkout surface in the
workspace docs. It is a placeholder until the checkout UI copy and the
receipt/confirmation copy are finalized and rendered in the dashboard.

## What belongs here

- Checkout copy: hero, plan cards, CTA, price framing, guarantee/limitation
  lines that match the product's actual TOS.
- Receipt and confirmation copy shown after purchase.
- Edge-case copy: expired links, already-subscribed, payment failed, plan
  mismatch, cancellation flow messaging.

## What does not belong here

- Implementation details of the payment provider — those stay in code and
  infra docs.
- Promotional claims that the product cannot currently back up.

## Status

Scaffolded. Copy pending the final Couchdrop checkout screen.

## Receipt artifact note

When the release workflow runs, it writes a `RELEASE_RECEIPT.txt` artifact
in `dist/` and a `RELEASE_RECEIPT.txt` in the bench report folder. Those
receipt files are the workflow-level analog of the checkout receipt: they
prove the artifact bundle was produced and signed in that run. The product
receipt copy shown to a paying user should match that same level of proof
without overpromising.

## Checkout copy direction

- Lead with what the product does, not with adjectives.
- Say what is included and what is not, in plain language.
- State the refund stance plainly. If the offering is non-refundable, the
  checkout screen should say so before the user commits, not after.
- Do not say "open source" — the license is BUSL-1.1 source-available.
