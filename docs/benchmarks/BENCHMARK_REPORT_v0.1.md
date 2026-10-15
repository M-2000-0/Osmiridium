# Osmiridium Benchmark Report — v0.1 Draft

This is a draft report structure. It should reflect the actual benchmark
workflow and current CLI bench story, and it should be honest about what is still
directional.

## What we measured

- Party join / session creation latency
- Protocol step throughput vs party count
- MAC verification cost
- Result reconstruction time for result sizes

## How we ran it

- CLI bench entry point via `osmiridium-cli bench --size <N> --repeats <R>`.
- Nightly matrix in `.github/workflows/bench.yml` across multiple targets.
- Local run via `cargo build --release -p osmiridium-cli` then the bench command.

## What we can say today

- The harness exists.
- The nightly workflow exists.
- The local bench command exists.

## What we cannot say precisely yet

- Firm per-target medians until CLI bench emits structured numbers and the report
  combines them.
- A regression floor until CI uses structured output and a threshold.

## Recommended framing

- Treat v0.1 as a baseline, not a victory lap.
- Include the platform and invocation details so the numbers are reproducible
  when they exist.
- Say plainly that benchmarks are directional until structured output is wired.

## What belongs in the final report

- Platforms tested
- Benchmark commands
- Result tables when available
- Notes on variance and repetition
- Honest limitations

## Draft conclusion

Osmiridium has a usable benchmark story at v0.1: a CLI entry point, a nightly
workflow, and a local run path. The next step is structured output and a real
report that combines per-target numbers.

---

This draft is placeholder until actual numbers and the chosen reporting format
are available.
