import numpy as np
import pytest

from src.gamma_test import critical_value, efficiency_test, null_distribution, p_value


@pytest.mark.parametrize("prefix_length", [1, 2, 3])
def test_mean_and_variance_of_the_asymptotic_law(prefix_length: int) -> None:
    law = null_distribution(100, prefix_length)
    shape, scale = 2 ** (prefix_length - 1), 1 / (100 * np.log(2))
    assert law.mean() == pytest.approx(shape * scale)
    assert law.var() == pytest.approx(shape * scale**2)


@pytest.mark.parametrize("alpha", [0.05, 0.01, 0.001])
@pytest.mark.parametrize("n", [50, 100, 1000])
def test_critical_value_closed_form_for_one_symbol(alpha: float, n: int) -> None:
    assert critical_value(alpha, n, 1) == pytest.approx(-np.log(alpha) / (n * np.log(2)))


def test_critical_values_of_one_hundred_observations() -> None:
    values = [critical_value(a, 100, 1) for a in (0.05, 0.01, 0.001)]
    assert values == pytest.approx([0.0432, 0.0664, 0.0997], abs=1e-4)


def test_critical_value_decreases_as_one_over_n() -> None:
    assert critical_value(0.05, 200, 1) == pytest.approx(critical_value(0.05, 100, 1) / 2)


def test_p_value_inverts_critical_value() -> None:
    assert p_value(critical_value(0.01, 300, 2), 300, 2) == pytest.approx(0.01)
    assert p_value(0.0, 300, 2) == pytest.approx(1.0)


def test_efficiency_test_rejects_only_large_information() -> None:
    result = efficiency_test(np.array([0.01, 0.2]), 100, 1, 0.05)
    assert result["reject"].tolist() == [False, True]
    assert result["p_value"][0] > 0.05 > result["p_value"][1]
    assert result["critical_value"] == pytest.approx(0.04322, abs=1e-5)


@pytest.mark.parametrize("alpha", [0.0, 1.0, -0.1])
def test_rejects_invalid_level(alpha: float) -> None:
    with pytest.raises(ValueError):
        critical_value(alpha, 100, 1)


def test_rejects_negative_information_and_empty_sample() -> None:
    with pytest.raises(ValueError):
        p_value(-0.1, 100, 1)
    with pytest.raises(ValueError):
        null_distribution(0, 1)
