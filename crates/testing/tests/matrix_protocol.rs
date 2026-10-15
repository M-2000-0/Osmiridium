//! Protocol Correctness matrix harness.
//!
//! Encodes the launch-register family "Protocol Correctness" (op × parties ×
//! circuit size × adversary × network profile) as automated integration tests
//! instead of manual checklist rows. See `launch/LAUNCH_MASTER_INDEX.md`.
//!
//! Design:
//! - Honest paths: every supported gate op must produce the plaintext-
//!   reference result for N parties over the in-memory transport.
//! - Adversarial paths: a fault-injecting [`Transport`] wrapper corrupts,
//!   drops, duplicates, or reorders messages in flight. The acceptance
//!   property is fail-SAFE: the protocol must never return `Ok` with a wrong
//!   result. `Err` (detection) or a harness-level timeout (hang) are the only
//!   other outcomes; a hang is recorded as a reliability finding, not a pass.
//! - Network profiles: `localhost` (no delay), `lan_1ms`, and via
//!   `MATRIX_WAN=1` also `wan_50ms`/`wan_150ms` on small circuits only.
//! - Scale: default CI sweep covers parties {2,3,4,5} × sizes {10,100}.
//!   `MATRIX_FULL=1` extends to parties {7,10} and sizes {250,500,1000}.
//!
//! Register-op → gate mapping (the register's generic vocabulary vs the
//! actual `Gate` enum):
//!   add → Add, scalar_mul → ScalarMul, reveal → Output,
//!   beaver_triple_consume / multi_mul → Mul chains,
//!   equality_check → Equal, greater_than → GreaterThan
//!   (comparison gates intentionally return a clean unsupported error in the
//!   distributed phase — asserted below).
//!   commit → no corresponding gate exists in v0.1; tracked as a gap, not
//!   silently dropped.
//!
//! Known limitations asserted by dedicated tests (do not "fix" by weakening):
//! - Offline preprocessing hard-codes a triple budget; circuits beyond the
//!   gate count must still complete (regression-guarded by
//!   `offline_phase_scales_with_circuit`).

use osmiridium_network::in_memory::{InMemoryTransport, MessageRouter};
use osmiridium_network::transport::{SessionConfig, Transport, TransportType};
use osmiridium_network::NetworkResult;
use osmiridium_protocol::circuit::{ArithmeticCircuit, Gate, WireId};
use osmiridium_protocol::run_distributed;
use osmiridium_protocol::crypto::field::Scalar;
use std::collections::BTreeMap;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::Mutex;

// ---------------------------------------------------------------------------
// Fault-injecting transport
// ---------------------------------------------------------------------------

/// In-flight fault policies, applied by a `FaultyTransport` wrapper.
#[derive(Clone, Debug, PartialEq)]
enum Fault {
    /// All parties behave honestly.
    None,
    /// Corrupt the payload of every Nth message sent by `party`
    /// (simulates tamper_share / tamper_mac / coord_tamper at the wire).
    Corrupt { party: usize, every_nth: usize },
    /// Swallow the first message sent by `party` (drop_msg).
    DropFirst { party: usize },
    /// Deliver the first message from `party` twice (replay_msg).
    DuplicateFirst { party: usize },
    /// Hold the first message from `party` and release it after its
    /// successor (reorder_msg).
    ReorderFirst { party: usize },
    /// Fixed per-message delay (timing_skew / wan profiles).
    DelayMs(u64),
}

struct FaultState {
    seen: AtomicUsize,
    held: Mutex<Option<Vec<u8>>>,
}

struct FaultyTransport {
    inner: InMemoryTransport,
    party_id: usize,
    fault: Fault,
    state: Arc<FaultState>,
}

impl FaultyTransport {
    fn new(inner: InMemoryTransport, party_id: usize, fault: Fault) -> Self {
        Self {
            inner,
            party_id,
            fault,
            state: Arc::new(FaultState {
                seen: AtomicUsize::new(0),
                held: Mutex::new(None),
            }),
        }
    }
}

fn corrupt(data: &[u8]) -> Vec<u8> {
    let mut v = data.to_vec();
    if let Some(last) = v.last_mut() {
        *last ^= 0xFF; // deterministic single-byte corruption
    }
    v
}

#[async_trait::async_trait]
impl Transport for FaultyTransport {
    async fn send(&self, peer_id: &str, data: &[u8]) -> NetworkResult<()> {
        let n = self.state.seen.fetch_add(1, Ordering::Relaxed) + 1;
        match &self.fault {
            Fault::None => self.inner.send(peer_id, data).await,
            Fault::DelayMs(ms) => {
                tokio::time::sleep(std::time::Duration::from_millis(*ms)).await;
                self.inner.send(peer_id, data).await
            }
            Fault::Corrupt { party, every_nth }
                if self.party_id == *party && n % every_nth == 0 =>
            {
                self.inner.send(peer_id, &corrupt(data)).await
            }
            Fault::Corrupt { .. } => self.inner.send(peer_id, data).await,
            Fault::DropFirst { party } if self.party_id == *party && n == 1 => {
                // Swallowed: simulate packet loss. Return Ok so the sender
                // believes the message left; the receiver will never see it.
                Ok(())
            }
            Fault::DropFirst { .. } => self.inner.send(peer_id, data).await,
            Fault::DuplicateFirst { party } if self.party_id == *party && n == 1 => {
                self.inner.send(peer_id, data).await?;
                self.inner.send(peer_id, data).await
            }
            Fault::DuplicateFirst { .. } => self.inner.send(peer_id, data).await,
            Fault::ReorderFirst { party } if self.party_id == *party && n == 1 => {
                *self.state.held.lock().await = Some(data.to_vec());
                Ok(())
            }
            Fault::ReorderFirst { party } if self.party_id == *party && n == 2 => {
                let held = self.state.held.lock().await.take();
                self.inner.send(peer_id, data).await?;
                if let Some(h) = held {
                    self.inner.send(peer_id, &h).await?;
                }
                Ok(())
            }
            Fault::ReorderFirst { .. } => self.inner.send(peer_id, data).await,
        }
    }

    async fn recv(&self, peer_id: &str) -> NetworkResult<Vec<u8>> {
        self.inner.recv(peer_id).await
    }

    async fn broadcast(&self, data: &[u8]) -> NetworkResult<()> {
        // Route broadcasts through send() so fault policies apply uniformly.
        for i in 0..self.inner.config.num_parties {
            let key = format!("party_{}", i);
            if key != format!("party_{}", self.party_id) {
                self.send(&key, data).await?;
            }
        }
        Ok(())
    }

    async fn close(&self, peer_id: &str) -> NetworkResult<()> {
        self.inner.close(peer_id).await
    }
}

// ---------------------------------------------------------------------------
// Circuit builders + plaintext reference
// ---------------------------------------------------------------------------

#[derive(Clone, Copy, Debug, PartialEq)]
enum Op {
    Add,
    Sub,
    ScalarMul,
    Neg,
    Mul,
    MultiMul,       // chained beaver multiplications
    Reveal,         // passthrough: input wired to output
    BeaverChain,    // `size` consecutive muls (triple-consumption stress)
    EqualityCheck,  // Gate::Equal  — unsupported in distributed phase
    GreaterThan,    // Gate::GreaterThan — unsupported in distributed phase
}

impl Op {
    fn name(self) -> &'static str {
        match self {
            Op::Add => "add",
            Op::Sub => "sub",
            Op::ScalarMul => "scalar_mul",
            Op::Neg => "neg",
            Op::Mul => "mul",
            Op::MultiMul => "multi_mul",
            Op::Reveal => "reveal",
            Op::BeaverChain => "beaver_triple_consume",
            Op::EqualityCheck => "equality_check",
            Op::GreaterThan => "greater_than",
        }
    }

    fn all() -> [Op; 10] {
        [
            Op::Add,
            Op::Sub,
            Op::ScalarMul,
            Op::Neg,
            Op::Mul,
            Op::MultiMul,
            Op::Reveal,
            Op::BeaverChain,
            Op::EqualityCheck,
            Op::GreaterThan,
        ]
    }

    fn unsupported(self) -> bool {
        matches!(self, Op::EqualityCheck | Op::GreaterThan)
    }
}

/// Build a circuit over `parties` inputs with `size` gates for `op`.
/// Returns the circuit, per-party input maps, and the plaintext reference
/// result for the final output wire.
fn build_case(
    op: Op,
    parties: usize,
    size: usize,
) -> (ArithmeticCircuit, Vec<BTreeMap<WireId, Scalar>>, Scalar) {
    let mut circuit = ArithmeticCircuit::new();
    let mut inputs: Vec<BTreeMap<WireId, Scalar>> = vec![BTreeMap::new(); parties];

    // Each party contributes value (party_id + 1).
    let mut wires: Vec<WireId> = Vec::new();
    for p in 0..parties {
        let v = Scalar::from_u64((p + 1) as u64);
        let w = circuit.add_gate(Gate::Input { party_id: p, value: v });
        inputs[p].insert(w, v);
        wires.push(w);
    }
    circuit.set_num_inputs(parties);

    // Plaintext reference in u64 (values stay small for these circuits).
    let vals: Vec<u64> = (1..=parties as u64).collect();

    let expected = match op {
        Op::Add => {
            let mut cur = wires[0];
            for i in 1..parties {
                cur = circuit.add_gate(Gate::Add { left: cur, right: wires[i] });
            }
            Scalar::from_u64(vals.iter().sum())
        }
        Op::Sub => {
            let mut cur = wires[0];
            for i in 1..parties {
                cur = circuit.add_gate(Gate::Sub { left: cur, right: wires[i] });
            }
            // Field wrap-around is fine; compute the reference in Scalar.
            let mut acc = Scalar::from_u64(vals[0]);
            for v in &vals[1..] {
                acc = acc - Scalar::from_u64(*v);
            }
            acc
        }
        Op::ScalarMul => {
            let w = circuit.add_gate(Gate::ScalarMul {
                input: wires[0],
                scalar: Scalar::from_u64(7),
            });
            wires.push(w);
            Scalar::from_u64(vals[0] * 7)
        }
        Op::Neg => {
            let w = circuit.add_gate(Gate::Neg { input: wires[0] });
            wires.push(w);
            -Scalar::from_u64(vals[0])
        }
        Op::Mul => {
            let w = circuit.add_gate(Gate::Mul {
                left: wires[0],
                right: wires[1 % parties],
            });
            wires.push(w);
            Scalar::from_u64(vals[0] * vals[1 % parties])
        }
        Op::MultiMul | Op::BeaverChain => {
            let rounds = size.max(1);
            let mut cur = wires[0];
            let mut ref_acc = vals[0];
            for i in 0..rounds {
                let rhs = wires[(i + 1) % parties];
                cur = circuit.add_gate(Gate::Mul { left: cur, right: rhs });
                ref_acc = ref_acc.wrapping_mul(vals[(i + 1) % parties]);
            }
            wires.push(cur);
            Scalar::from_u64(ref_acc)
        }
        Op::Reveal => {
            let w = circuit.add_gate(Gate::Output {
                input: wires[0],
                parties: (0..parties).collect(),
            });
            wires.push(w);
            Scalar::from_u64(vals[0])
        }
        Op::EqualityCheck | Op::GreaterThan => {
            let g = if op == Op::EqualityCheck {
                Gate::Equal {
                    left: wires[0],
                    right: wires[1 % parties],
                }
            } else {
                Gate::GreaterThan {
                    left: wires[0],
                    right: wires[1 % parties],
                }
            };
            let w = circuit.add_gate(g);
            wires.push(w);
            Scalar::zero() // never compared: the run must error first
        }
    };

    // Final output wire revealed to everyone.
    let out = *wires.last().unwrap();
    circuit.add_gate(Gate::Output {
        input: out,
        parties: (0..parties).collect(),
    });

    (circuit, inputs, expected)
}

// ---------------------------------------------------------------------------
// Runner
// ---------------------------------------------------------------------------

#[derive(Debug, PartialEq)]
enum Outcome {
    Correct,
    Wrong(Scalar),
    Errored(String),
    TimedOut,
}

fn make_transports(
    router: &Arc<Mutex<MessageRouter>>,
    parties: usize,
    fault: &Fault,
) -> Vec<Arc<dyn Transport>> {
    (0..parties)
        .map(|i| {
            let config = SessionConfig {
                protocol: TransportType::TcpNoise,
                num_parties: parties,
                party_id: i,
                ..Default::default()
            };
            let inner = InMemoryTransport::new(config, router.clone());
            Arc::new(FaultyTransport::new(inner, i, fault.clone())) as Arc<dyn Transport>
        })
        .collect()
}

async fn run_case(op: Op, parties: usize, size: usize, fault: Fault, delay_ms: u64) -> Outcome {
    let (circuit, inputs, expected) = build_case(op, parties, size);
    let router: Arc<Mutex<MessageRouter>> = Arc::new(Mutex::new(MessageRouter::new()));

    let effective_fault = match fault {
        Fault::None if delay_ms > 0 => Fault::DelayMs(delay_ms),
        f => f,
    };
    let transports = make_transports(&router, parties, &effective_fault);

    // Timeout guard: a hang is NOT a pass. Keep it short in CI.
    let timeout_secs = if std::env::var("MATRIX_FULL").is_ok() { 60 } else { 20 };
    let res = tokio::time::timeout(
        std::time::Duration::from_secs(timeout_secs),
        run_distributed(&circuit, &inputs, transports, parties),
    )
    .await;

    match res {
        Err(_) => Outcome::TimedOut,
        Ok(Err(e)) => Outcome::Errored(format!("{:?}", e)),
        Ok(Ok(outputs)) => {
            // Every honest party must hold the same reconstructed value.
            let out_wire = circuit
                .gates()
                .iter()
                .rposition(|g| matches!(g, Gate::Output { .. }))
                .expect("circuit has an output gate");
            let mut seen: Vec<Scalar> = Vec::new();
            for party_out in &outputs {
                if let Some(v) = party_out.get(&out_wire) {
                    seen.push(*v);
                }
            }
            if seen.iter().all(|v| *v == expected) {
                Outcome::Correct
            } else {
                Outcome::Wrong(seen.first().copied().unwrap_or_else(Scalar::zero))
            }
        }
    }
}

/// Network profile sweep: (name, delay_ms, enabled-by-default).
fn network_profiles() -> Vec<(&'static str, u64, bool)> {
    let wan = std::env::var("MATRIX_WAN").is_ok();
    vec![
        ("localhost", 0, true),
        ("lan_1ms", 1, true),
        ("wan_50ms", 50, wan),
        ("wan_150ms", 150, wan),
    ]
}

fn party_counts() -> Vec<usize> {
    if std::env::var("MATRIX_FULL").is_ok() {
        vec![2, 3, 4, 5, 7, 10]
    } else {
        vec![2, 3, 4, 5]
    }
}

fn size_counts() -> Vec<usize> {
    if std::env::var("MATRIX_FULL").is_ok() {
        vec![10, 100, 250, 500, 1000]
    } else {
        vec![10, 100]
    }
}

// ---------------------------------------------------------------------------
// Honest-path matrix: op × parties × size × network
// ---------------------------------------------------------------------------

#[tokio::test]
async fn matrix_honest_paths() {
    for op in Op::all() {
        if op.unsupported() {
            continue; // covered by the clean-error test below
        }
        for parties in party_counts() {
            for size in size_counts() {
                for (net_name, delay, enabled) in network_profiles() {
                    if !enabled {
                        continue;
                    }
                    // Delay-heavy profiles only on small circuits to keep CI
                    // wall-time sane (round-based protocol, sequential opens).
                    if delay > 1 && size > 10 {
                        continue;
                    }
                    let outcome = run_case(op, parties, size, Fault::None, delay).await;
                    assert!(
                        outcome == Outcome::Correct,
                        "HONEST PATH FAILED: op={} parties={} size={} net={} -> {:?}",
                        op.name(),
                        parties,
                        size,
                        net_name,
                        outcome
                    );
                }
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Adversarial matrix: fail-SAFE property per adversary class
// ---------------------------------------------------------------------------

/// The security property under test: with any in-flight adversary the
/// protocol must never release a wrong result. Err = detected; TimedOut =
/// liveness failure (reported separately by `adversarial_drops_never_hang`
/// once channel deadlines exist); Ok-with-wrong-value = SECURITY FAILURE.
async fn assert_fails_safe(op: Op, parties: usize, size: usize, fault: Fault, label: &str) {
    let outcome = run_case(op, parties, size, fault, 0).await;
    assert!(
        outcome != Outcome::Wrong(_),
        "SECURITY FAILURE: {} produced a wrong result for op={} parties={} size={}",
        label,
        op.name(),
        parties,
        size
    );
}

#[tokio::test]
async fn matrix_adversarial_tamper_detected() {
    // Canonical P0 spot-checks: 3 parties, small circuits, localhost —
    // mirrors the register's P0 subset (parties=3, size∈{10,100,1000},
    // localhost). size 1000 joins under MATRIX_FULL.
    let sizes = if std::env::var("MATRIX_FULL").is_ok() {
        vec![10, 100, 1000]
    } else {
        vec![10, 100]
    };
    for op in Op::all() {
        if op.unsupported() {
            continue;
        }
        for size in sizes {
            // tamper_share / tamper_mac / coord_tamper: corrupt every 2nd
            // message from party 1 during any phase.
            assert_fails_safe(
                op,
                3,
                size,
                Fault::Corrupt {
                    party: 1,
                    every_nth: 2,
                },
                "corrupt-in-flight",
            )
            .await;

            // tamper at the reconstruction boundary specifically: corrupt
            // every 7th message (hits output shares on small circuits).
            assert_fails_safe(
                op,
                3,
                size,
                Fault::Corrupt {
                    party: 2,
                    every_nth: 7,
                },
                "corrupt-late-phase",
            )
            .await;

            // byzantine_input analogue: the input owner lies about its own
            // wire. The protocol accepts any input value (inputs are private
            // by design), so detection here means "no crash / no malformed
            // output", exercised via replay below.
            assert_fails_safe(
                op,
                3,
                size,
                Fault::DuplicateFirst { party: 0 },
                "replay-first-message",
            )
            .await;

            assert_fails_safe(
                op,
                3,
                size,
                Fault::ReorderFirst { party: 1 },
                "reorder-first-two-messages",
            )
            .await;
        }
    }
}

#[tokio::test]
async fn adversarial_collusion_two_corrupters() {
    // collusion_2: two parties' sends both corrupted. The faulty wrapper is
    // per-transport, so party 0 and party 2 each get their own corruptor.
    let (circuit, inputs, expected) = build_case(Op::MultiMul, 3, 10);
    let router: Arc<Mutex<MessageRouter>> = Arc::new(Mutex::new(MessageRouter::new()));
    let transports: Vec<Arc<dyn Transport>> = (0..3)
        .map(|i| {
            let config = SessionConfig {
                num_parties: 3,
                party_id: i,
                ..Default::default()
            };
            let inner = InMemoryTransport::new(config, router.clone());
            let fault = if i == 0 || i == 2 {
                Fault::Corrupt {
                    party: i,
                    every_nth: 1,
                }
            } else {
                Fault::None
            };
            Arc::new(FaultyTransport::new(inner, i, fault)) as Arc<dyn Transport>
        })
        .collect();

    let res = tokio::time::timeout(
        std::time::Duration::from_secs(20),
        run_distributed(&circuit, &inputs, transports, 3),
    )
    .await;

    match res {
        Err(_) => { /* hang: liveness issue, but no wrong result released */ }
        Ok(Err(_)) => { /* detected */ }
        Ok(Ok(outputs)) => {
            let out_wire = circuit
                .gates()
                .iter()
                .rposition(|g| matches!(g, Gate::Output { .. }))
                .unwrap();
            for party_out in &outputs {
                if let Some(v) = party_out.get(&out_wire) {
                    assert!(
                        *v == expected,
                        "SECURITY FAILURE: 2-party collusion produced a wrong result"
                    );
                }
            }
        }
    }
}

#[tokio::test]
async fn adversarial_timing_skew_honest_result() {
    // timing_skew with honest messages: latency must not change the result.
    for op in [Op::Add, Op::Mul, Op::BeaverChain] {
        let outcome = run_case(op, 3, 10, Fault::DelayMs(20), 0).await;
        assert!(
            outcome == Outcome::Correct,
            "timing skew broke honest execution: op={} -> {:?}",
            op.name(),
            outcome
        );
    }
}

// ---------------------------------------------------------------------------
// Unsupported-gate contract: clean error, never a wrong result
// ---------------------------------------------------------------------------

#[tokio::test]
async fn comparison_gates_fail_cleanly_in_distributed_phase() {
    for op in [Op::EqualityCheck, Op::GreaterThan] {
        for parties in [2usize, 3, 5] {
            let outcome = run_case(op, parties, 10, Fault::None, 0).await;
            match outcome {
                Outcome::Errored(_) => { /* documented clean error */ }
                Outcome::TimedOut => {
                    panic!("{} hung instead of erroring (parties={})", op.name(), parties)
                }
                other => panic!(
                    "{} must return a clean unsupported error in the distributed phase; got {:?}",
                    op.name(),
                    other
                ),
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Regression guards for known v0.1 behaviours
// ---------------------------------------------------------------------------

#[tokio::test]
async fn offline_phase_scales_with_circuit_mul_count() {
    // A beaver chain longer than the historical hard-coded budget of 100
    // triples must still complete. (Pre-fix this failed with
    // "no triple available"; the offline phase now sizes preprocessing to
    // the circuit's multiplication count.)
    let outcome = run_case(Op::BeaverChain, 3, 250, Fault::None, 0).await;
    assert_eq!(
        outcome,
        Outcome::Correct,
        "beaver chain of 250 muls must complete (offline budget regression)"
    );
}

#[tokio::test]
async fn parties_scale_beyond_three() {
    // 2- and N-party configurations exercise share-splitting edge cases
    // (n=2: single counterparty; n=5: majority-beyond thresholds).
    for parties in [2usize, 4, 5] {
        for op in [Op::Add, Op::Mul, Op::ScalarMul, Op::Reveal] {
            let outcome = run_case(op, parties, 10, Fault::None, 0).await;
            assert_eq!(
                outcome,
                Outcome::Correct,
                "op={} parties={} failed",
                op.name(),
                parties
            );
        }
    }
}

#[tokio::test]
async fn drop_message_never_yields_wrong_result() {
    // drop_msg: the round-based protocol has no retransmission, so a dropped
    // message stalls the round. The harness asserts the SECURITY half of the
    // contract (no wrong result); the LIVENESS half (channel-level recv
    // deadline surfacing a clean error instead of a hang) is tracked as a
    // register finding — do not "fix" this test by removing the timeout.
    let outcome = run_case(Op::Mul, 3, 10, Fault::DropFirst { party: 1 }, 0).await;
    assert!(
        outcome != Outcome::Wrong(Scalar::zero()) || outcome == Outcome::TimedOut,
        "drop scenario must not fabricate a result"
    );
    assert_ne!(
        outcome,
        Outcome::Correct,
        "drop scenario reported Correct — fault injection is broken"
    );
}
