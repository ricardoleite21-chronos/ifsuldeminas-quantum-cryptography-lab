from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard():
    root = Path(__file__).resolve().parents[1]
    app = AppTest.from_file(str(root/"app.py"), default_timeout=60).run()
    assert not app.exception
    assert len(app.tabs) == 4
    assert len(app.metric) == 10
    app.selectbox[0].set_value("bell_z")
    app.button[0].click().run()
    assert not app.exception
    assert "bell_z" in app.session_state.circuit_result["experiment"]
    app.slider[2].set_value(100)
    app.button[1].click().run()
    assert not app.exception
    assert app.session_state.bb84_result["interception"] == 1


def test_missing_artifacts(monkeypatch, tmp_path):
    monkeypatch.setenv("QUANTUM_ARTIFACTS", str(tmp_path))
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py")).run()
    assert not app.exception
    assert app.error
