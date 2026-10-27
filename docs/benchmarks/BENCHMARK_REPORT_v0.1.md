# Benchmark Report — v0.1

This is the v0.1 benchmark baseline document.

It describes what exists, how to run it, and what we can and cannot say yet. It
is not a victory lap. If firm per-target numbers are available later, this
document can be updated with a results section.

## What we measured

- Party join / session creation latency
- Protocol step throughput vs party count
- MAC verification cost
- Result reconstruction time for result sizes

## How to run it

Local run:

- Build the CLI with `cargo build --release -p osmiridium-cli`
- Run the bench command with `osmiridium-cli bench --size <N> --repeats <R>`

Automated run:

- The nightly matrix lives in `.github/workflows/bench.yml`
- The workflow runs across multiple targets and uploads artifacts

## What exists today

- The CLI bench entry point exists.
- The nightly benchmark workflow exists.
- A local bench run path exists.

## What we cannot say precisely yet

- Firm per-target medians until CLI bench emits structured numbers and the report
  combines them.
- A regression floor until CI uses structured output and a threshold.

## Recommended framing

- Treat v0.1 as a baseline, not a claim of numerical superiority.
- Include the platform and invocation details so the numbers are reproducible
  when they exist.
- Say plainly that benchmarks are directional until structured output is wired.

## What belongs in the final report

- Platforms tested
- Benchmark commands
- Result tables when available
- Notes on variance and repetition
- Honest limitations

## Final statement

Osmiridium has a usable benchmark story at v0.1: a CLI entry point, a nightly
workflow, and a local run path.

The next step is structured output and a real report that combines per-target
numbers.

Until then, this document is a baseline.
