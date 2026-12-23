import numpy as np
import pytest

from src.error_bound import exact_remainder, g_function, lah_number, remainder_bound


def test_lah_numbers_of_order_four() -> None:
    assert [lah_number(4, l) for l in range(1, 5)] == [24, 36, 12, 1]
    with pytest.raises(ValueError):
        lah_number(4, 5)


def test_bound_matches_term_by_term_evaluation_of_equation_10() -> None:
    q, n = 2, 200
    base = 2**5 * 0.5 / (15 * np.log(2))
    series = (
        24 * base / 9 ** 0.5
        + 36 * base**2 / 19 ** 0.5
        + 12 * base**3 / 29 ** 0.5
        + base**4 / 39 ** 0.5
    )
    expected = (1 / 96) * 1.0 ** 0.5 * 7**3 * series * n ** (-1.75)
    assert remainder_bound(n, q, 0.5, 1.0) == pytest.approx(expected)


def test_smaller_q_is_tighter_up_to_one_thousand() -> None:
    n = np.arange(50, 1001)
    curves = [remainder_bound(n, q, 0.5, 1.0) for q in (2, 3, 4, 5)]
    for lower, upper in zip(curves, curves[1:]):
        assert np.all(lower < upper)


@pytest.mark.parametrize("q", [2, 3, 4, 5])
def test_bound_decay_rate(q: int) -> None:
    ratio = remainder_bound(2000, q, 0.5, 1.0) / remainder_bound(1000, q, 0.5, 1.0)
    assert ratio == pytest.approx(2 ** (-2 + 1 / (2 * q)))


@pytest.mark.parametrize("n", [50, 200, 1000])
def test_exact_remainder_is_below_the_bound(n: int) -> None:
    assert abs(exact_remainder(n, 0.5, 1.0)) < remainder_bound(n, 2, 0.5, 1.0)


def test_exact_remainder_matches_direct_expectation() -> None:
    from scipy.stats import binom

    n, p, t = 12, 0.5, 1.0
    m = np.arange(n + 1)
    direct = np.sum(binom.pmf(m, n, 0.5) * g_function(t, m / n, p)) - 1 - 1j * t * p / (2 * np.log(2) * n)
    assert exact_remainder(n, p, t) == pytest.approx(direct, abs=1e-12)


def test_g_at_the_end_points() -> None:
    expected = np.exp(1j * 0.5 * (np.log2(0.5) - np.log2(0.25)))
    assert g_function(1.0, np.array([0.0, 1.0]), 0.5) == pytest.approx([expected, expected])
    assert g_function(1.0, np.array(0.5), 0.5) == pytest.approx(1.0)


@pytest.mark.parametrize("q", [1, 2.5])
def test_rejects_invalid_holder_exponent(q: float) -> None:
    with pytest.raises(ValueError):
        remainder_bound(100, q, 0.5, 1.0)


def test_rejects_invalid_arguments() -> None:
    with pytest.raises(ValueError):
        remainder_bound(0, 2, 0.5, 1.0)
    with pytest.raises(ValueError):
        exact_remainder(0, 0.5, 1.0)
    with pytest.raises(ValueError):
        g_function(1.0, np.array(1.5), 0.5)
