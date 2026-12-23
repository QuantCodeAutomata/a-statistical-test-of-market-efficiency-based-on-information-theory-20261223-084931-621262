import numpy as np
import pytest

from data.generate_synthetic import generate_bernoulli_paths
from src.gamma_test import null_distribution
from src.simulation import ks_against_null, ks_critical_values, simulate_market_information


def test_bernoulli_paths_shape_values_and_seed() -> None:
    first = generate_bernoulli_paths(2000, 50, np.random.default_rng(3))
    again = generate_bernoulli_paths(2000, 50, np.random.default_rng(3))
    assert first.shape == (2000, 50)
    assert set(np.unique(first)) <= {0, 1}
    assert np.array_equal(first, again)
    assert first.mean() == pytest.approx(0.5, abs=0.01)


@pytest.mark.parametrize("arguments", [(0, 5, 0.5), (5, 0, 0.5), (5, 5, 1.5)])
def test_bernoulli_paths_reject_invalid_input(arguments: tuple) -> None:
    n_paths, length, probability = arguments
    with pytest.raises(ValueError):
        generate_bernoulli_paths(n_paths, length, np.random.default_rng(0), probability)


@pytest.mark.parametrize("prefix_length", [1, 2])
def test_simulated_mean_matches_asymptotic_mean(prefix_length: int) -> None:
    values = simulate_market_information(2000, prefix_length, 4000, np.random.default_rng(5))
    law = null_distribution(2000, prefix_length)
    standard_error = law.std() / np.sqrt(values.size)
    assert abs(values.mean() - law.mean()) < 4 * standard_error


def test_inefficient_market_is_far_from_the_null_law() -> None:
    values = simulate_market_information(500, 1, 200, np.random.default_rng(6), probability=0.8)
    assert np.mean(values > null_distribution(500, 1).isf(0.001)) > 0.99


def test_ks_distance_falls_with_sample_size() -> None:
    rng = np.random.default_rng(7)
    small = ks_against_null(simulate_market_information(10, 1, 1000, rng), 10, 1)
    large = ks_against_null(simulate_market_information(500, 1, 1000, rng), 500, 1)
    assert small[0] > 2 * large[0]
    assert small[1] < 0.001 < large[1]


def test_ks_critical_values_of_one_thousand_draws() -> None:
    values = ks_critical_values((0.05, 0.01, 0.001), 1000)
    assert values == pytest.approx([0.0428, 0.0513, 0.0615], abs=5e-4)
