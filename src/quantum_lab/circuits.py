"""Quantum circuit experiments and exact Bloch coordinates."""
from __future__ import annotations

import math

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Pauli, Statevector
from qiskit_aer import AerSimulator

EXPERIMENTS = ("zero", "x", "superposition", "phase", "bell_z", "bell_x", "ghz")


def circuit(name: str, measure: bool = False) -> QuantumCircuit:
    if name not in EXPERIMENTS:
        raise ValueError(f"Unknown experiment: {name}")
    width = 3 if name == "ghz" else 2 if name.startswith("bell") else 1
    qc = QuantumCircuit(width, name=name)
    if name == "x":
        qc.x(0)
    elif name == "superposition":
        qc.h(0)
    elif name == "phase":
        qc.h(0)
        qc.s(0)
    elif name.startswith("bell"):
        qc.h(0)
        qc.cx(0, 1)
        if name == "bell_x":
            qc.h([0, 1])
    elif name == "ghz":
        qc.h(0)
        qc.cx(0, 1)
        qc.cx(0, 2)
    if measure:
        qc.measure_all()
    return qc


def exact_probabilities(name: str) -> dict[str, float]:
    state = Statevector.from_instruction(circuit(name))
    return {str(k): float(v) for k, v in state.probabilities_dict().items()}


def bloch(theta: float, phi: float) -> tuple[float, float, float]:
    """Exact expectations of Pauli X, Y and Z for RY(theta) then RZ(phi)."""
    if not math.isfinite(theta) or not math.isfinite(phi):
        raise ValueError("Angles must be finite")
    qc = QuantumCircuit(1)
    qc.ry(theta, 0)
    qc.rz(phi, 0)
    state = Statevector.from_instruction(qc)
    return tuple(float(state.expectation_value(Pauli(p)).real) for p in ("X", "Y", "Z"))


def simulate(name: str, shots: int = 2048, seed: int = 42) -> dict:
    if not isinstance(shots, int) or not 1 <= shots <= 100_000:
        raise ValueError("shots must be an integer from 1 to 100000")
    if not isinstance(seed, int) or not 0 <= seed < 2**32:
        raise ValueError("seed must be a nonnegative 32-bit integer")
    qc = circuit(name, measure=True)
    backend = AerSimulator(max_parallel_threads=1)
    compiled = transpile(qc, backend, seed_transpiler=seed, num_processes=1)
    counts = backend.run(compiled, shots=shots, seed_simulator=seed).result().get_counts()
    exact = exact_probabilities(name)
    labels = sorted(set(exact) | set(counts))
    total_variation = 0.5 * sum(abs(exact.get(k, 0) - counts.get(k, 0) / shots) for k in labels)
    return {"experiment": name, "qubits": qc.num_qubits, "shots": shots, "seed": seed,
            "engine": backend.name, "counts": {k: int(counts.get(k, 0)) for k in labels},
            "exact_probabilities": exact, "total_variation_distance": total_variation}
