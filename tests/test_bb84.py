import numpy as np
import pytest

from quantum_lab.bb84 import (
    BB84Config,
    expected_qber,
    prepare_measure,
    sample_measurements,
    simulate_bb84,
    wilson_interval,
)


def test_matching_bases_deterministic():
    bits = np.array([0, 1, 0, 1]*50)
    bases = np.array([0, 0, 1, 1]*50)
    assert np.array_equal(bits, sample_measurements(bits, bases, bases, 123))


def test_mismatch_is_random():
    n = 2000
    observed = sample_measurements(np.zeros(n), np.zeros(n), np.ones(n), 99)
    assert 0.44 < observed.mean() < 0.56


def test_readout_error_one():
    bits = np.array([0, 1]*30)
    assert np.array_equal(1-bits, sample_measurements(bits, np.zeros(60), np.zeros(60), 2, 1.0))


def test_empty_batch():
    empty = np.array([], dtype=int)
    assert len(sample_measurements(empty, empty, empty, 42)) == 0


def test_ideal_bb84():
    r = simulate_bb84(BB84Config(4096, 0, 0, 42))
    assert r["qber"] == 0
    assert r["sifted"] + r["discarded"] == r["rounds"]
    assert 0.46 < r["sift_rate"] < 0.54
    assert r["intercepted"] == 0


def test_full_interception():
    r = simulate_bb84(BB84Config(8192, 1.0, 0, 17))
    assert r["intercepted"] == 8192
    assert 0.21 < r["qber"] < 0.29
    assert r["qber_expected"] == 0.25


def test_noisy_bb84():
    r = simulate_bb84(BB84Config(8192, 0, 0.1, 12))
    assert 0.07 < r["qber"] < 0.13
    assert r["qber_expected"] == 0.1


def test_seeded_repeat():
    config = BB84Config(512, 0.3, 0.02, 321)
    assert simulate_bb84(config) == simulate_bb84(config)


@pytest.mark.parametrize("intercept,noise,expected", [(0, 0, 0), (1, 0, .25), (1, .1, .3), (.4, .02, .116)])
def test_formula(intercept, noise, expected):
    assert expected_qber(intercept, noise) == pytest.approx(expected)


def test_interval():
    low, high = wilson_interval(25, 100)
    assert low < .25 < high
    assert wilson_interval(0, 0) == (None, None)
    assert wilson_interval(0, 10)[0] == 0
    with pytest.raises(ValueError):
        wilson_interval(11, 10)


@pytest.mark.parametrize("kwargs", [{"rounds": 0}, {"interception": 1.1}, {"readout_error": -0.1}, {"seed": -1}])
def test_bad_config(kwargs):
    with pytest.raises(ValueError):
        BB84Config(**kwargs)


def test_bad_bits():
    with pytest.raises(ValueError):
        prepare_measure(2, 0, 0)
    with pytest.raises(ValueError):
        sample_measurements(np.array([0, 1]), np.array([0]), np.array([0]), 1)
    with pytest.raises(ValueError):
        sample_measurements(np.array([2]), np.array([0]), np.array([0]), 1)
