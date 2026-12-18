import math

import pytest

from quantum_lab.circuits import EXPERIMENTS, bloch, circuit, exact_probabilities, simulate


@pytest.mark.parametrize(("name", "states"), [
    ("zero", {"0": 1.0}),
    ("x", {"1": 1.0}),
    ("superposition", {"0": 0.5, "1": 0.5}),
    ("phase", {"0": 0.5, "1": 0.5}),
    ("bell_z", {"00": 0.5, "11": 0.5}),
    ("bell_x", {"00": 0.5, "11": 0.5}),
    ("ghz", {"000": 0.5, "111": 0.5}),
])
def test_exact_probabilities(name, states):
    actual = {k: v for k, v in exact_probabilities(name).items() if v > 1e-10}
    assert actual == pytest.approx(states)


@pytest.mark.parametrize("name", EXPERIMENTS)
def test_aer_measurement(name):
    result = simulate(name, shots=1024, seed=17)
    assert sum(result["counts"].values()) == 1024
    assert result["engine"] == "aer_simulator"
    assert result["total_variation_distance"] < 0.1


def test_bloch_axes():
    assert bloch(0, 0) == pytest.approx((0, 0, 1), abs=1e-9)
    assert bloch(math.pi/2, 0) == pytest.approx((1, 0, 0), abs=1e-9)
    assert bloch(math.pi/2, math.pi/2) == pytest.approx((0, 1, 0), abs=1e-9)
    assert bloch(math.pi, 0) == pytest.approx((0, 0, -1), abs=1e-9)


def test_repeated_seed():
    assert simulate("bell_z", 100, 42) == simulate("bell_z", 100, 42)


@pytest.mark.parametrize("function,args", [
    (circuit, ("invalid",)),
    (simulate, ("zero", 0)),
    (simulate, ("zero", 200, -1)),
    (bloch, (math.nan, 0)),
])
def test_invalid(function, args):
    with pytest.raises(ValueError):
        function(*args)
