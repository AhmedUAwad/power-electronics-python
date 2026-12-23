import numpy as np
import pytest

from converters import design, duty_cycle
from inverter import quasi_square, thd, waveform
from simulate import measure, simulate

CASES = [("buck", 24, 12, 60, 100e3), ("boost", 12, 24, 48, 100e3), ("buck-boost", 12, 18, 36, 100e3)]


@pytest.mark.parametrize("kind,vin,vout,p,fs", CASES)
def test_formulas_match_simulation(kind, vin, vout, p, fs):
    d = design(kind, vin, vout, p, fs)
    _, i_l, v = simulate(d)
    m = measure(d, i_l, v)
    assert m["v_out"] == pytest.approx(d.vout, rel=0.02)
    assert m["i_l"] == pytest.approx(d.i_l, rel=0.02)
    assert m["di_l"] == pytest.approx(d.di_l, rel=0.03)
    assert m["dv_out"] == pytest.approx(d.dv_out, rel=0.05)


@pytest.mark.parametrize("kind,vin,vout,p,fs", CASES)
def test_critical_inductance_is_the_ccm_edge(kind, vin, vout, p, fs):
    d = design(kind, vin, vout, p, fs, ripple_i=2.0)     # ripple is twice the average
    assert d.L == pytest.approx(d.L_crit)


def test_worked_example_by_hand():
    d = design("buck", 24, 12, 60, 100e3, ripple_i=0.3, ripple_v=0.01)
    assert d.duty == pytest.approx(0.5)
    assert d.L == pytest.approx(40e-6)          # 12 * 0.5 / (100e3 * 1.5)
    assert d.C == pytest.approx(15.625e-6)      # 1.5 / (8 * 100e3 * 0.12)


@pytest.mark.parametrize("args", [("buck", 12, 24), ("boost", 24, 12), ("cuk", 12, 24), ("buck", 0, 5)])
def test_impossible_requests_are_refused(args):
    with pytest.raises(ValueError):
        duty_cycle(*args)


def test_square_wave_thd():
    assert thd(100) == pytest.approx(0.4834, abs=1e-4)


def test_thirty_degrees_removes_the_third_harmonic():
    assert quasi_square(3, 100, 30) == pytest.approx(0, abs=1e-9)
    assert thd(100, 30) == pytest.approx(0.3108, abs=1e-4)


@pytest.mark.parametrize("n", [1, 3, 5, 7])
def test_harmonics_match_numerical_integration(n):
    theta = (np.arange(200_000) + 0.5) * 2 * np.pi / 200_000
    b_n = 2 * np.mean(waveform(theta, 100, 20) * np.sin(n * theta))
    assert abs(b_n) == pytest.approx(quasi_square(n, 100, 20), rel=1e-3)
