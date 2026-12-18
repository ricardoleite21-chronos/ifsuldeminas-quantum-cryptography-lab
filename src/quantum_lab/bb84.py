"""Educational BB84 simulation. No secret keys are generated or stored.

Every preparation/measurement is sampled by Qiskit Aer. Random bases and bits
are reproducible pseudorandom teaching inputs, not cryptographic entropy.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from itertools import product

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError


@dataclass(frozen=True)
class BB84Config:
    rounds: int = 2048
    interception: float = 0.0
    readout_error: float = 0.0
    seed: int = 42

    def __post_init__(self) -> None:
        if not isinstance(self.rounds, int) or not 1 <= self.rounds <= 50_000:
            raise ValueError("rounds must be an integer from 1 to 50000")
        for value in (self.interception, self.readout_error):
            if not math.isfinite(value) or not 0 <= value <= 1:
                raise ValueError("probabilities must be within [0, 1]")
        if not isinstance(self.seed, int) or not 0 <= self.seed < 2**32:
            raise ValueError("seed must be a nonnegative 32-bit integer")


def prepare_measure(bit: int, preparation_basis: int, measurement_basis: int) -> QuantumCircuit:
    """Prepare a state in Z (0) or X (1), then measure in the selected basis."""
    if any(x not in (0, 1) for x in (bit, preparation_basis, measurement_basis)):
        raise ValueError("bit and bases must be binary")
    qc = QuantumCircuit(1, 1)
    if bit:
        qc.x(0)
    if preparation_basis:
        qc.h(0)
    if measurement_basis:
        qc.h(0)
    qc.measure(0, 0)
    return qc


def sample_measurements(bits: np.ndarray, bases: np.ndarray, measurements: np.ndarray,
                        seed: int, readout_error: float = 0.0) -> np.ndarray:
    """Batch at most eight circuit types, then scatter Aer outcomes to rounds."""
    if len(bits) != len(bases) or len(bits) != len(measurements):
        raise ValueError("input lengths must match")
    if any(not np.isin(values, [0, 1]).all() for values in (bits, bases, measurements)):
        raise ValueError("all values must be binary")
    result = np.empty(len(bits), dtype=np.int8)
    groups, circuits = [], []
    for bit, base, measure in product((0, 1), repeat=3):
        indices = np.flatnonzero((bits == bit) & (bases == base) & (measurements == measure))
        if len(indices):
            groups.append(indices)
            circuits.append(prepare_measure(bit, base, measure))
    if not groups:
        return result
    noise = NoiseModel()
    if readout_error > 0:
        p = readout_error
        noise.add_all_qubit_readout_error(ReadoutError([[1-p, p], [p, 1-p]]))
    backend = AerSimulator(noise_model=noise, max_parallel_threads=1, max_parallel_experiments=1)
    compiled = transpile(circuits, backend, seed_transpiler=seed, num_processes=1)
    sampled = backend.run(compiled, shots=max(map(len, groups)), memory=True,
                          seed_simulator=seed).result()
    for i, group in enumerate(groups):
        outcomes = sampled.get_memory(i)[:len(group)]
        result[group] = np.asarray(outcomes, dtype=np.int8)
    return result


def wilson_interval(errors: int, total: int) -> tuple[float | None, float | None]:
    """Approximate 95% interval for a binomial proportion, including endpoints."""
    if not isinstance(errors, int) or not isinstance(total, int) or not 0 <= errors <= total:
        raise ValueError("expected 0 <= errors <= total")
    if total == 0:
        return None, None
    z = 1.959963984540054
    p = errors / total
    denom = 1 + z*z/total
    center = (p + z*z/(2*total))/denom
    half = z * math.sqrt(p*(1-p)/total + z*z/(4*total*total))/denom
    return max(0.0, center-half), min(1.0, center+half)


def expected_qber(interception: float, readout_error: float) -> float:
    """Ideal intercept-resend with random basis + independent symmetric readout."""
    disturbance = interception / 4
    return disturbance + readout_error - 2 * disturbance * readout_error


def simulate_bb84(config: BB84Config) -> dict:
    rng = np.random.default_rng(config.seed)
    n = config.rounds
    alice_bits = rng.integers(0, 2, n, dtype=np.int8)
    alice_bases = rng.integers(0, 2, n, dtype=np.int8)
    bob_bases = rng.integers(0, 2, n, dtype=np.int8)
    intercepted = rng.random(n) < config.interception
    eve_bases = rng.integers(0, 2, n, dtype=np.int8)
    transmitted_bits, transmitted_bases = alice_bits.copy(), alice_bases.copy()
    if intercepted.any():
        eve_results = sample_measurements(alice_bits[intercepted], alice_bases[intercepted],
                                          eve_bases[intercepted], int(rng.integers(1, 2**31)))
        transmitted_bits[intercepted] = eve_results
        transmitted_bases[intercepted] = eve_bases[intercepted]
    bob_bits = sample_measurements(transmitted_bits, transmitted_bases, bob_bases,
                                   int(rng.integers(1, 2**31)), config.readout_error)
    matching = alice_bases == bob_bases
    sifted = int(np.count_nonzero(matching))
    errors = int(np.count_nonzero((alice_bits != bob_bits) & matching))
    qber = errors / sifted if sifted else None
    low, high = wilson_interval(errors, sifted)
    return {**asdict(config), "engine": "aer_simulator", "intercepted": int(intercepted.sum()),
            "sifted": sifted, "discarded": n-sifted, "errors": errors,
            "sift_rate": sifted/n, "qber": qber, "qber_expected": expected_qber(
                config.interception, config.readout_error),
            "qber_ci_low": low, "qber_ci_high": high}
