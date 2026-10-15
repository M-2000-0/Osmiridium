# Custom Per-Party Inputs via REST — Draft

## The problem

Today, custom per-party inputs flow through CLI/execute_distributed. That is fine
for operator-driven runs, but REST-only deployments need a way to run real
circuits with custom inputs without going through the CLI path.

## The current limitation

In v0.1.0-alpha, `POST /sessions/:id/execute` runs the default circuit
(sum-then-square). A non-empty JSON body is rejected with
`422 custom_circuit_not_supported`. That is intentional, not an oversight.

## What a REST path would need to express

At minimum:
- which session to execute,
- per-party inputs in a way the coordinator can turn into shares,
- the circuit or gate set if the default is not enough,
- authentication and rate limiting consistent with the rest of the API.

## Options

### 1. Extend execute with a custom-input body

Add a new request shape that lets a caller supply per-party inputs and select a
circuit. This is the most direct REST fix.

Tradeoff: more API surface and more validation work; also more to audit.

### 2. Document a multipart flow

Keep execute as the default, and document how to set up inputs through a sequence
of REST calls before execution.

Tradeoff: less new API surface, but more procedural complexity for REST-only
users.

### 3. Keep REST demo/eval and route custom work to CLI

State clearly that REST is the demo/eval path for now and that custom circuits
belong to the CLI.

Tradeoff: honest and easy, but less useful for REST-only deployments.

## Recommendation for v0.1

For now, be explicit: REST `execute` runs the default circuit. If you need custom
inputs, use the CLI path. If REST-only deployments need custom inputs, that is a
real feature decision and implementation task, not a quick docs fix.

## Acceptance

- The API docs say what REST execute does and does not support.
- The limitation is visible before a user commits to REST-only usage.
- Any future custom-input REST path is added with its own auth, validation, and
  audit treatment.

---

This draft is a proposal, not a committed API change.
