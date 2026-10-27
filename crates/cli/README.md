# osmiridium-cli

Command-line interface — the shipped binary.

```bash
cargo run -p osmiridium-cli -- test --parties 3
cargo run -p osmiridium-cli -- keygen --parties 3
cargo run -p osmiridium-cli -- create-session --name demo --circuit ./circuit.json
cargo run -p osmiridium-cli -- execute --session <uuid>
cargo run -p osmiridium-cli -- verify --addr 0.0.0.0 --port 8080 --grpc-port 50051 --tls-cert ./data/certs/ca.crt --tls-key ./data/certs/ca.key
# `serve` is an alias for `verify`:
cargo run -p osmiridium-cli -- serve --addr 127.0.0.1 --port 18080 --grpc-port 0
cargo run -p osmiridium-cli -- bench --size 100 --repeats 10
cargo run -p osmiridium-cli -- config --config ./config.toml
```

`config` prints effective values, source file, validation errors, and
security warnings (default key, plaintext, ephemeral storage).
`verify`/`serve` warns on insecure defaults at startup; see
`docs/troubleshooting.md` for 401/429/422 recovery.

Config via `config.example.toml` or env (`OSMOSMPC_*`), `--config` flag, and `--log-format json|text` / `OSMOSMPC_LOG_FORMAT`.

License: BUSL-1.1.
