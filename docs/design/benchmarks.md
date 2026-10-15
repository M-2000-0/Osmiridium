# Benchmarks

Osmiridium benchmarks run via `osmiridium-cli bench --size <N> --repeats <R>`
and are scheduled nightly in `.github/workflows/bench.yml`.

## Current harness

- CLI bench entry point on the testing/coordinator path.
- Matrix: `x86_64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`,
  `aarch64-apple-darwin`, `x86_64-pc-windows-msvc`.
- Artifacts upload per target; report generated from artifacts.

## What we measure

- Party join / session create latency
- Protocol step throughput vs party count
- MAC verification cost
- Reconstruction time for result sizes

## Reporting

Nightlies produce `bench-report.md` from artifacts. Once CLI bench emits
structured numbers, the report will combine per-target medians and trend lines.

## Local run

```bash
cargo build --release -p osmiridium-cli
./target/release/osmiridium-cli bench --size 100 --repeats 1000
```

## Notes

Benchmarks are not yet a regression gate. Treat them as directional until
CI integrates structured output and a floor.

See `docs/RELEASE_ENGINEERING.md` for the bench workflow matrix and the
release register mapping.
