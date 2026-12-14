from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


def encode_qubit(bit, basis):
    """Prepare a BB84 quantum state."""

    circuit = QuantumCircuit(1, 1)

    if bit == 1:
        circuit.x(0)

    if basis == 1:
        circuit.h(0)

    return circuit


def measure_qubit(circuit, basis):
    """Measure a qubit using the selected basis."""

    if basis == 1:
        circuit.h(0)

    circuit.measure(0, 0)

    simulator = AerSimulator()
    result = simulator.run(circuit, shots=1).result()
    counts = result.get_counts()

    return int(max(counts, key=counts.get))