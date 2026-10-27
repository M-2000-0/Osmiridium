//! Test harness for running multi-party SPDZ computations in-process.
//!
//! Provides utilities for setting up N parties with in-memory transports
//! and running protocol phases without network overhead.

use osmiridium_crypto::field::Scalar;
use osmiridium_network::Identity;
use osmiridium_protocol::circuit::{ArithmeticCircuit, Gate};

/// Configuration for a test party.
pub struct TestParty {
    pub party_id: usize,
    pub identity: Identity,
}

impl TestParty {
    pub fn new(party_id: usize) -> Self {
        Self {
            party_id,
            identity: Identity::generate(party_id, &format!("party-{}", party_id)),
        }
    }
}

/// Set up N test parties.
pub fn setup_parties(n: usize) -> Vec<TestParty> {
    (0..n).map(TestParty::new).collect()
}

/// Build a simple circuit for testing: inputs wired directly to outputs.
pub fn passthrough_circuit(values: &[u64]) -> ArithmeticCircuit {
    let mut circuit = ArithmeticCircuit::new();
    for (i, &v) in values.iter().enumerate() {
        let input = circuit.add_gate(Gate::Input {
            party_id: i,
            value: Scalar::from_u64(v),
        });
        circuit.add_gate(Gate::Output {
            input,
            parties: vec![i],
        });
    }
    circuit.set_num_inputs(values.len());
    circuit
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_setup_parties() {
        let parties = setup_parties(3);
        assert_eq!(parties.len(), 3);
        assert_eq!(parties[0].party_id, 0);
        assert_eq!(parties[2].party_id, 2);
    }

    #[test]
    fn test_passthrough_circuit() {
        let circuit = passthrough_circuit(&[10, 20, 30]);
        assert!(circuit.validate().is_ok());
        assert_eq!(circuit.num_gates(), 6);
    }
}
