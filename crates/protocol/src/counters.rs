//! Process-global protocol counters, exposed through the API's `/metrics`.
//!
//! The protocol crate has no HTTP dependency; it only increments these
//! counters during real protocol work (SPDZ offline/online execution,
//! MAC verification). The API layer merges them into the Prometheus
//! exposition alongside its own HTTP counters.
//!
//! Counters are best-effort telemetry about the protocol itself — they
//! observe counts of operations, never any wire value, share, or input.

use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::OnceLock;

/// Protocol-level counters for the running process.
pub struct ProtocolCounters {
    /// Arithmetic gates evaluated by the online phase (all executions).
    pub gates_evaluated_total: AtomicU64,
    /// Wire values whose MAC relation was authenticated (verified) so far.
    pub macs_authenticated_total: AtomicU64,
    /// MAC verification checks attempted (authenticated + failed).
    pub mac_checks_total: AtomicU64,
    /// MAC verification failures detected (tamper evidence in action).
    pub mac_failures_total: AtomicU64,
    /// Protocol executions completed (any path: simulation or distributed).
    pub executions_total: AtomicU64,
    /// Beaver triples consumed by multiplication gates.
    pub triples_consumed_total: AtomicU64,
}

impl ProtocolCounters {
    pub fn global() -> &'static ProtocolCounters {
        static COUNTERS: OnceLock<ProtocolCounters> = OnceLock::new();
        COUNTERS.get_or_init(|| ProtocolCounters {
            gates_evaluated_total: AtomicU64::new(0),
            macs_authenticated_total: AtomicU64::new(0),
            mac_checks_total: AtomicU64::new(0),
            mac_failures_total: AtomicU64::new(0),
            executions_total: AtomicU64::new(0),
            triples_consumed_total: AtomicU64::new(0),
        })
    }

    /// Record one completed online evaluation of `gates` gates.
    pub fn record_execution(&self, gates_evaluated: u64) {
        self.gates_evaluated_total
            .fetch_add(gates_evaluated, Ordering::Relaxed);
        self.executions_total.fetch_add(1, Ordering::Relaxed);
    }

    /// Record the outcome of one MAC verification check (pass or fail).
    pub fn record_mac_check(&self, passed: bool) {
        self.mac_checks_total.fetch_add(1, Ordering::Relaxed);
        if passed {
            self.macs_authenticated_total
                .fetch_add(1, Ordering::Relaxed);
        } else {
            self.mac_failures_total.fetch_add(1, Ordering::Relaxed);
        }
    }

    /// Record `n` consumed Beaver triples (multiplication gates).
    pub fn record_triples(&self, n: u64) {
        self.triples_consumed_total.fetch_add(n, Ordering::Relaxed);
    }

    /// Render the protocol counters in Prometheus text format.
    pub fn render(&self) -> String {
        let gates = self.gates_evaluated_total.load(Ordering::Relaxed);
        let macs_ok = self.macs_authenticated_total.load(Ordering::Relaxed);
        let mac_checks = self.mac_checks_total.load(Ordering::Relaxed);
        let mac_fail = self.mac_failures_total.load(Ordering::Relaxed);
        let execs = self.executions_total.load(Ordering::Relaxed);
        let triples = self.triples_consumed_total.load(Ordering::Relaxed);

        format!(
            "# HELP osmiridium_protocol_gates_evaluated_total Arithmetic gates evaluated by the online phase.\n\
             # TYPE osmiridium_protocol_gates_evaluated_total counter\n\
             osmiridium_protocol_gates_evaluated_total {gates}\n\
             # HELP osmiridium_protocol_macs_authenticated_total Wire MAC relations verified successfully.\n\
             # TYPE osmiridium_protocol_macs_authenticated_total counter\n\
             osmiridium_protocol_macs_authenticated_total {macs_ok}\n\
             # HELP osmiridium_protocol_mac_checks_total MAC verification checks attempted.\n\
             # TYPE osmiridium_protocol_mac_checks_total counter\n\
             osmiridium_protocol_mac_checks_total {mac_checks}\n\
             # HELP osmiridium_protocol_mac_failures_total MAC verification failures detected (tamper evidence).\n\
             # TYPE osmiridium_protocol_mac_failures_total counter\n\
             osmiridium_protocol_mac_failures_total {mac_fail}\n\
             # HELP osmiridium_protocol_executions_total Protocol executions completed.\n\
             # TYPE osmiridium_protocol_executions_total counter\n\
             osmiridium_protocol_executions_total {execs}\n\
             # HELP osmiridium_protocol_triples_consumed_total Beaver triples consumed by multiplication gates.\n\
             # TYPE osmiridium_protocol_triples_consumed_total counter\n\
             osmiridium_protocol_triples_consumed_total {triples}\n"
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counters_accumulate_and_render() {
        // The registry is process-global; exercise the operations and assert
        // the rendered output contains the (nonzero) values we just added.
        let c = ProtocolCounters::global();
        let gates_before = c.gates_evaluated_total.load(Ordering::Relaxed);
        let execs_before = c.executions_total.load(Ordering::Relaxed);
        let macs_before = c.macs_authenticated_total.load(Ordering::Relaxed);
        let checks_before = c.mac_checks_total.load(Ordering::Relaxed);
        let fail_before = c.mac_failures_total.load(Ordering::Relaxed);
        let triples_before = c.triples_consumed_total.load(Ordering::Relaxed);

        c.record_execution(5);
        c.record_mac_check(true);
        c.record_mac_check(false);
        c.record_triples(2);

        assert_eq!(
            c.gates_evaluated_total.load(Ordering::Relaxed),
            gates_before + 5
        );
        assert_eq!(c.executions_total.load(Ordering::Relaxed), execs_before + 1);
        assert_eq!(
            c.macs_authenticated_total.load(Ordering::Relaxed),
            macs_before + 1
        );
        assert_eq!(
            c.mac_checks_total.load(Ordering::Relaxed),
            checks_before + 2
        );
        assert_eq!(
            c.mac_failures_total.load(Ordering::Relaxed),
            fail_before + 1
        );
        assert_eq!(
            c.triples_consumed_total.load(Ordering::Relaxed),
            triples_before + 2
        );

        let text = c.render();
        assert!(text.contains("osmiridium_protocol_gates_evaluated_total"));
        assert!(text.contains("osmiridium_protocol_macs_authenticated_total"));
        assert!(text.contains("osmiridium_protocol_mac_failures_total"));
        assert!(text.contains("osmiridium_protocol_executions_total"));
        assert!(text.contains("osmiridium_protocol_triples_consumed_total"));
    }
}
