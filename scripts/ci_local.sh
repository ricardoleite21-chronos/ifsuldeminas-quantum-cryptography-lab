#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"
python -m ruff check .
python -m quantum_lab.cli --out output
python scripts/verify_artifacts.py
python -m pytest --cov=quantum_lab --cov=app --cov-report=term-missing
python scripts/build_notebook.py
