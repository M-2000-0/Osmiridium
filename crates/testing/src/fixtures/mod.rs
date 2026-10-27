//! Reusable test fixtures for Osmiridium SMPC.
//!
//! Provides pre-built circuits, key shares, and party configurations
//! for use across integration and unit tests.

use osmiridium_crypto::field::Scalar;
use osmiridium_protocol::circuit::{ArithmeticCircuit, Gate};

/// Create a simple addition circuit: output = a + b.
pub fn addition_circuit(a_val: u64, b_val: u64) -> (ArithmeticCircuit, Scalar, Scalar) {
    let mut circuit = ArithmeticCircuit::new();
    let a = circuit.add_gate(Gate::Input {
        party_id: 0,
        value: Scalar::from_u64(a_val),
    });
    let b = circuit.add_gate(Gate::Input {
        party_id: 1,
        value: Scalar::from_u64(b_val),
    });
    let sum = circuit.add_gate(Gate::Add { left: a, right: b });
    let _out = circuit.add_gate(Gate::Output {
        input: sum,
        parties: vec![0, 1],
    });
    circuit.set_num_inputs(2);
    (circuit, Scalar::from_u64(a_val), Scalar::from_u64(b_val))
}

/// Create a multiplication circuit: output = a * b.
pub fn multiplication_circuit(a_val: u64, b_val: u64) -> (ArithmeticCircuit, Scalar, Scalar) {
    let mut circuit = ArithmeticCircuit::new();
    let a = circuit.add_gate(Gate::Input {
        party_id: 0,
        value: Scalar::from_u64(a_val),
    });
    let b = circuit.add_gate(Gate::Input {
        party_id: 1,
        value: Scalar::from_u64(b_val),
    });
    let prod = circuit.add_gate(Gate::Mul { left: a, right: b });
    let _out = circuit.add_gate(Gate::Output {
        input: prod,
        parties: vec![0, 1],
    });
    circuit.set_num_inputs(2);
    (circuit, Scalar::from_u64(a_val), Scalar::from_u64(b_val))
}

/// Create a chained circuit: output = (a + b) * c.
pub fn chained_circuit(
    a_val: u64,
    b_val: u64,
    c_val: u64,
) -> (ArithmeticCircuit, Scalar, Scalar, Scalar) {
    let mut circuit = ArithmeticCircuit::new();
    let a = circuit.add_gate(Gate::Input {
        party_id: 0,
        value: Scalar::from_u64(a_val),
    });
    let b = circuit.add_gate(Gate::Input {
        party_id: 1,
        value: Scalar::from_u64(b_val),
    });
    let c = circuit.add_gate(Gate::Input {
        party_id: 2,
        value: Scalar::from_u64(c_val),
    });
    let sum = circuit.add_gate(Gate::Add { left: a, right: b });
    let prod = circuit.add_gate(Gate::Mul {
        left: sum,
        right: c,
    });
    let _out = circuit.add_gate(Gate::Output {
        input: prod,
        parties: vec![0, 1, 2],
    });
    circuit.set_num_inputs(3);
    (
        circuit,
        Scalar::from_u64(a_val),
        Scalar::from_u64(b_val),
        Scalar::from_u64(c_val),
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_addition_circuit_valid() {
        let (circuit, _, _) = addition_circuit(3, 7);
        assert!(circuit.validate().is_ok());
        assert_eq!(circuit.num_gates(), 4);
    }

    #[test]
    fn test_multiplication_circuit_valid() {
        let (circuit, _, _) = multiplication_circuit(5, 11);
        assert!(circuit.validate().is_ok());
        assert_eq!(circuit.count_mul_gates(), 1);
    }

    #[test]
    fn test_chained_circuit_valid() {
        let (circuit, _, _, _) = chained_circuit(2, 3, 4);
        assert!(circuit.validate().is_ok());
        assert_eq!(circuit.count_mul_gates(), 1);
    }
}
