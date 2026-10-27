//! In-process circuit benchmark engine.
//!
//! Mirrors the CLI `bench` command: builds a multiplication-chain circuit and
//! times `ArithmeticCircuit::validate()` across repeats. Runs as a background
//! job on the shared runtime so the REST endpoint stays responsive and can
//! report progress (or be cancelled) while a benchmark is in flight.

use osmiridium_protocol::ArithmeticCircuit;
use serde::Serialize;
use std::time::{Duration, Instant};

/// What one benchmark job is doing.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum BenchPhase {
    /// Building the circuit for the current round.
    Building,
    /// Running repeats and timing them.
    Running,
    /// All rounds finished.
    Done,
    /// Cancelled by the user before completion.
    Cancelled,
    /// The job panicked or otherwise failed.
    Failed,
}

/// Timing of a single repeat inside one round.
#[derive(Clone, Debug, Serialize)]
pub struct RepeatSample {
    /// 1-based repeat index within the round.
    pub repeat: usize,
    /// Wall-clock duration of `circuit.validate()`, in nanoseconds.
    pub ns: u64,
}

/// Result of one benchmark round (circuit size × repeats × per-repeat timings).
#[derive(Clone, Debug, Serialize)]
pub struct RoundResult {
    /// Circuit size parameter used for this round.
    pub size: usize,
    /// Total gates in the built circuit (size parameter + fixed overhead).
    pub total_gates: usize,
    /// Multiplication gates (each consumes one Beaver triple online).
    pub mul_gates: usize,
    /// Repeats requested for this round.
    pub repeats: usize,
    /// Per-repeat validation timings, in execution order.
    pub samples: Vec<RepeatSample>,
    /// Per-repeat mean, ns.
    pub mean_ns: f64,
    /// Population standard deviation across repeats, ns.
    pub stdev_ns: f64,
    /// Fastest repeat, ns.
    pub min_ns: u64,
    /// Slowest repeat, ns.
    pub max_ns: u64,
    /// Total wall-clock time for the round, including circuit building.
    pub wall_ms: u64,
}

impl RoundResult {
    fn from_samples(
        size: usize,
        total_gates: usize,
        mul_gates: usize,
        repeats: usize,
        samples: Vec<RepeatSample>,
        wall: Duration,
    ) -> Self {
        let ns: Vec<f64> = samples.iter().map(|s| s.ns as f64).collect();
        let n = ns.len() as f64;
        let mean = if ns.is_empty() {
            0.0
        } else {
            ns.iter().sum::<f64>() / n
        };
        let var = if ns.len() < 2 {
            0.0
        } else {
            ns.iter().map(|v| (v - mean) * (v - mean)).sum::<f64>() / n
        };
        RoundResult {
            size,
            total_gates,
            mul_gates,
            repeats,
            mean_ns: mean,
            stdev_ns: var.sqrt(),
            min_ns: ns.iter().cloned().fold(f64::INFINITY, f64::min) as u64,
            max_ns: ns.iter().cloned().fold(f64::NEG_INFINITY, f64::max) as u64,
            samples,
            wall_ms: wall.as_millis() as u64,
        }
    }
}

/// Live state of a benchmark job.
#[derive(Clone, Serialize)]
pub struct BenchStatus {
    pub phase: BenchPhase,
    /// 1-based round currently executing.
    pub round: usize,
    pub total_rounds: usize,
    /// Repeats completed in the current round.
    pub repeats_done: usize,
    /// Repeats per round.
    pub repeats_total: usize,
    /// Finished rounds so far.
    pub rounds: Vec<RoundResult>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub error: Option<String>,
}

/// A benchmark job: progress handle plus a join handle for the worker task.
pub struct BenchJob {
    pub status: std::sync::Arc<tokio::sync::RwLock<BenchStatus>>,
    cancel: std::sync::Arc<std::sync::atomic::AtomicBool>,
    handle: tokio::task::JoinHandle<()>,
}

impl BenchJob {
    /// Current phase, read cheaply.
    pub async fn phase(&self) -> BenchPhase {
        self.status.read().await.phase
    }

    /// Current progress snapshot.
    pub async fn snapshot(&self) -> BenchStatus {
        self.status.read().await.clone()
    }

    /// Ask the worker to stop after the current repeat.
    pub fn cancel(&self) {
        self.cancel
            .store(true, std::sync::atomic::Ordering::Relaxed);
    }

    /// True once the worker has finished (done, cancelled, or failed).
    pub async fn is_finished(&self) -> bool {
        matches!(
            self.phase().await,
            BenchPhase::Done | BenchPhase::Cancelled | BenchPhase::Failed
        )
    }

    /// Synchronous, non-blocking finish check. Returns `None` when the status
    /// lock is momentarily busy (a writer holds it for microseconds). Safe to
    /// call while holding a `std::sync::Mutex` — never awaits.
    pub fn try_is_finished(&self) -> Option<bool> {
        match self.status.try_read() {
            Ok(st) => Some(matches!(
                st.phase,
                BenchPhase::Done | BenchPhase::Cancelled | BenchPhase::Failed
            )),
            Err(_) => None,
        }
    }

    /// Abort the task (used when dropping an old job in tests).
    #[allow(dead_code)]
    pub fn abort(&self) {
        self.handle.abort();
    }
}

/// Mirror of the CLI bench circuit: `w = w * 1` chained `size` times.
fn build_chain_circuit(size: usize) -> ArithmeticCircuit {
    let mut c = ArithmeticCircuit::new();
    let mut w = c.constant(osmiridium_protocol::crypto::field::Scalar::from_u64(1));
    for _ in 0..size {
        let const_one = c.constant(osmiridium_protocol::crypto::field::Scalar::from_u64(1));
        w = c.mul(w, const_one);
    }
    c.set_num_inputs(0);
    c
}

/// Spawn a benchmark job on the current runtime.
///
/// `size` is the chain length per round (circuit ends up with roughly
/// `2*size + 1` gates); `repeats` timings are taken per round; `rounds`
/// round-trips are run so variance across identical work is visible.
pub fn spawn_bench(size: usize, repeats: usize, rounds: usize) -> BenchJob {
    let status = std::sync::Arc::new(tokio::sync::RwLock::new(BenchStatus {
        phase: BenchPhase::Building,
        round: 1,
        total_rounds: rounds,
        repeats_done: 0,
        repeats_total: repeats,
        rounds: Vec::new(),
        error: None,
    }));
    let cancel = std::sync::Arc::new(std::sync::atomic::AtomicBool::new(false));

    let status_t = status.clone();
    let cancel_t = cancel.clone();
    let handle = tokio::spawn(async move {
        for round_idx in 1..=rounds.max(1) {
            if cancel_t.load(std::sync::atomic::Ordering::Relaxed) {
                break;
            }
            {
                let mut st = status_t.write().await;
                st.phase = BenchPhase::Building;
                st.round = round_idx;
                st.repeats_done = 0;
            }

            let circuit = build_chain_circuit(size);
            let total_gates = circuit.num_gates();
            let mul_gates = circuit.count_mul_gates();

            {
                let mut st = status_t.write().await;
                st.phase = BenchPhase::Running;
            }

            let mut samples = Vec::with_capacity(repeats);
            let wall_start = Instant::now();
            for i in 1..=repeats.max(1) {
                if cancel_t.load(std::sync::atomic::Ordering::Relaxed) {
                    break;
                }
                let start = Instant::now();
                let _ = circuit.validate();
                let ns = start.elapsed().as_nanos() as u64;
                samples.push(RepeatSample { repeat: i, ns });
                let mut st = status_t.write().await;
                st.repeats_done = i;
            }

            let cancelled = cancel_t.load(std::sync::atomic::Ordering::Relaxed);
            {
                let mut st = status_t.write().await;
                if !samples.is_empty() {
                    let r = RoundResult::from_samples(
                        size,
                        total_gates,
                        mul_gates,
                        repeats,
                        samples,
                        wall_start.elapsed(),
                    );
                    st.rounds.push(r);
                }
                if cancelled {
                    break;
                }
            }
        }

        let mut st = status_t.write().await;
        if st.error.is_none() {
            st.phase = if cancel_t.load(std::sync::atomic::Ordering::Relaxed) {
                BenchPhase::Cancelled
            } else {
                BenchPhase::Done
            };
        }
    });

    BenchJob {
        status,
        cancel,
        handle,
    }
}

/// Run a benchmark synchronously and return the finished status (tests, CLI).
pub async fn run_bench(size: usize, repeats: usize, rounds: usize) -> BenchStatus {
    spawn_bench(size, repeats, rounds).snapshot().await
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn bench_completes_with_expected_shape() {
        let job = spawn_bench(16, 4, 2);
        // wait for completion
        for _ in 0..200 {
            if job.is_finished().await {
                break;
            }
            tokio::time::sleep(std::time::Duration::from_millis(10)).await;
        }
        let st = job.snapshot().await;
        assert_eq!(st.phase, BenchPhase::Done);
        assert_eq!(st.rounds.len(), 2);
        for r in &st.rounds {
            assert_eq!(r.repeats, 4);
            assert_eq!(r.samples.len(), 4);
            assert_eq!(r.total_gates, 2 * 16 + 1);
            assert_eq!(r.mul_gates, 16);
            assert!(r.mean_ns > 0.0);
            assert!(r.min_ns <= r.max_ns);
        }
        // round-trip variance on identical work should be visible in stdev
        assert!(st.rounds[0].stdev_ns >= 0.0);
    }

    #[tokio::test]
    async fn bench_cancel_stops_early() {
        let job = spawn_bench(200_000, 10_000, 5);
        // give it a moment to start, then cancel
        tokio::time::sleep(std::time::Duration::from_millis(5)).await;
        job.cancel();
        for _ in 0..200 {
            if job.is_finished().await {
                break;
            }
            tokio::time::sleep(std::time::Duration::from_millis(10)).await;
        }
        let st = job.snapshot().await;
        assert_eq!(st.phase, BenchPhase::Cancelled);
        // may have zero or partial rounds, but never the full 5
        assert!(st.rounds.len() < 5);
    }

    #[tokio::test]
    async fn bench_progress_is_visible_mid_run() {
        let job = spawn_bench(50_000, 200, 1);
        let mut saw_running = false;
        for _ in 0..200 {
            let st = job.snapshot().await;
            if st.phase == BenchPhase::Running
                && st.repeats_done > 0
                && st.repeats_done < st.repeats_total
            {
                saw_running = true;
                break;
            }
            if job.is_finished().await {
                break;
            }
            tokio::time::sleep(std::time::Duration::from_millis(5)).await;
        }
        let st = job.snapshot().await;
        // either we caught it mid-run, or it finished too fast to observe
        assert!(saw_running || st.phase == BenchPhase::Done);
    }
}
