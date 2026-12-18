"""Compare deterministic generated reports; versions can differ by Python patch."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
a, b = root/"artifacts", root/"output"
for name in ("bb84_scenarios.csv", "circuit_counts.csv", "circuits.json"):
    if (a/name).read_bytes() != (b/name).read_bytes():
        raise SystemExit(f"DIFF {name}: verify engine versions and platform")
    print(f"MATCH {name}")
baseline, current = [json.loads((d/"summary.json").read_text()) for d in (a,b)]
assert baseline["data_sha256"] == current["data_sha256"]
print("PASS: hashes of all numerical reports match")
