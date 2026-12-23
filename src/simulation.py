"""Monte Carlo distribution of the estimator under market efficiency (section 3.2.2)."""

import numpy as np
from scipy.stats import kstest, kstwo

from data.generate_synthetic import generate_bernoulli_paths
from src.gamma_test import null_distribution
from src.market_information import market_information


def simulate_market_information(
    n: int,
    prefix_length: int,
    n_trajectories: int,
    rng: np.random.Generator,
    probability: float = 0.5,
) -> np.ndarray:
    """Estimated market information of simulated efficient markets.

    Args:
        n: number of (prefix, suffix) windows per trajectory, so n + L symbols are drawn.
        prefix_length: number L of symbols in a prefix.
        n_trajectories: number of trajectories.
        rng: seeded NumPy generator.
        probability: probability of a price increase in the simulated market.

    Returns:
        Array of n_trajectories estimates.
    """
    paths = generate_bernoulli_paths(n_trajectories, n + prefix_length, rng, probability)
    return market_information(paths, prefix_length)


def ks_against_null(values: np.ndarray, n: int, prefix_length: int) -> tuple[float, float]:
    """One-sample Kolmogorov-Smirnov distance and p-value against the asymptotic law."""
    result = kstest(values, null_distribution(n, prefix_length).cdf)
    return float(result.statistic), float(result.pvalue)


def ks_critical_values(p_values: tuple[float, ...], sample_size: int) -> np.ndarray:
    """Two-sided KS distances whose p-value equals each entry of `p_values`."""
    return kstwo(sample_size).isf(np.asarray(p_values))
