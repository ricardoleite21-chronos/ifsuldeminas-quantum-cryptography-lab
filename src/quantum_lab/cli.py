"""Command-line runner of the experiments."""
import argparse
import json
from pathlib import Path

from quantum_lab.report import generate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument("--rounds", type=int, default=4096)
    parser.add_argument("--shots", type=int, default=2048)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(json.dumps(generate(args.out, args.rounds, args.shots, args.seed), indent=2))


if __name__ == "__main__":
    main()
