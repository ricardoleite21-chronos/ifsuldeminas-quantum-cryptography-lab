import hashlib
import json

import pandas as pd

from quantum_lab.cli import main
from quantum_lab.report import generate


def test_report_reproduction(tmp_path):
    a, b = tmp_path/"a", tmp_path/"b"
    first, second = generate(a, 512, 256, 42), generate(b, 512, 256, 42)
    assert first == second
    assert first["total_bb84_rounds"] == 5120
    for filename, sha in first["data_sha256"].items():
        assert hashlib.sha256((a/filename).read_bytes()).hexdigest() == sha
        assert (a/filename).read_bytes() == (b/filename).read_bytes()
    data = pd.read_csv(a/"bb84_scenarios.csv")
    assert (data.sifted + data.discarded == data.rounds).all()
    assert len(data) == 10


def test_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["cli", "--out", str(tmp_path), "--rounds", "64", "--shots", "128"])
    main()
    assert json.loads(capsys.readouterr().out)["experiments"] == 7
    assert (tmp_path/"circuit_counts.csv").exists()
