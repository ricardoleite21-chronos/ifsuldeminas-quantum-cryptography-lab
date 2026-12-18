"""Regenerate aggregates and report with explicit simulator versions."""
from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

import pandas as pd
import qiskit
import qiskit_aer

from quantum_lab.bb84 import BB84Config, simulate_bb84
from quantum_lab.circuits import EXPERIMENTS, simulate


def generate(out: Path, rounds: int = 4096, shots: int = 2048, seed: int = 42) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    circuit_rows = []
    experiments = []
    for name in EXPERIMENTS:
        result = simulate(name, shots, seed)
        experiments.append(result)
        for state, count in result["counts"].items():
            circuit_rows.append({"experiment": name, "outcome": state, "count": count,
                                 "observed_probability": count/shots,
                                 "exact_probability": result["exact_probabilities"].get(state, 0)})
    scenarios = [simulate_bb84(BB84Config(rounds, interception, noise, seed+idx))
                 for idx, (noise, interception) in enumerate(
                     (noise, interception) for noise in (0.0, 0.03)
                     for interception in (0.0, 0.25, 0.5, 0.75, 1.0))]
    pd.DataFrame(circuit_rows).to_csv(out / "circuit_counts.csv", index=False, float_format="%.8f")
    pd.DataFrame(scenarios).to_csv(out / "bb84_scenarios.csv", index=False, float_format="%.8f")
    (out / "circuits.json").write_text(json.dumps(experiments, indent=2) + "\n")
    summary = {"engine": "Qiskit Aer local", "python": platform.python_version(),
               "qiskit": qiskit.__version__, "qiskit_aer": qiskit_aer.__version__,
               "seed": seed, "experiments": len(experiments), "shots_per_experiment": shots,
               "bb84_scenarios": len(scenarios), "rounds_per_scenario": rounds,
               "total_bb84_rounds": rounds * len(scenarios),
               "data_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted(out.iterdir()) if p.name in
                               {"circuit_counts.csv", "bb84_scenarios.csv", "circuits.json"}}}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary
