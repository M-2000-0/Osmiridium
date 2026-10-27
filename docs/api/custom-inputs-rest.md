# Custom Per-Party Inputs via REST

## Current state

In v0.1.0-alpha, `POST /sessions/:id/execute` runs the default circuit
(sum-then-square).

A non-empty JSON body is rejected with `422 custom_circuit_not_supported`.

That is intentional.

## What REST execute does today

- It runs the session default circuit.
- It is useful for demo and evaluation.
- It is not a general custom-circuit API in this version.

## What REST execute does not support today

- Custom per-party inputs through REST.
- Custom circuits through REST.
- Anything beyond the default circuit via a non-empty request body.

## Why the limitation exists

Today, custom per-party inputs flow through CLI / `execute_distributed`.

That path is fine for operator-driven runs. REST-only deployments are the case
that is not yet fully served.

## What a future REST path would need

At minimum:

- which session to execute,
- per-party inputs in a way the coordinator can turn into shares,
- the circuit or gate set if the default is not enough,
- authentication and rate limiting consistent with the rest of the API.

## Options for later

### 1. Extend execute with a custom-input body

Add a request shape that lets a caller supply per-party inputs and select a
circuit.

Tradeoff: more API surface, more validation, more to audit.

### 2. Document a multipart flow

Keep execute as the default and document how to prepare inputs through a
sequence of REST calls before execution.

Tradeoff: less new API surface, more procedural complexity for REST-only users.

### 3. Keep REST demo/eval and route custom work to CLI

State clearly that REST is the demo/eval path for now and that custom circuits
belong to the CLI.

Tradeoff: honest and easy, but less useful for REST-only deployments.

## Decision for v0.1

For now:

- REST `execute` runs the default circuit.
- If you need custom inputs, use the CLI path.
- If REST-only deployments need custom inputs, that is a real feature decision
  and implementation task, not a quick docs fix.

## Acceptance

- The API docs say what REST execute does and does not support.
- The limitation is visible before a user commits to REST-only usage.
- Any future custom-input REST path is added with its own auth, validation, and
  audit treatment.
