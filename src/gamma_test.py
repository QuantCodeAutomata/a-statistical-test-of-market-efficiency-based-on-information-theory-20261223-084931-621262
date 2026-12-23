"""Asymptotic null law of the estimator and the efficiency test (sections 3.2.2 and 3.3)."""

import numpy as np
from scipy.stats import gamma
from scipy.stats.distributions import rv_frozen


def null_distribution(n: int, prefix_length: int) -> rv_frozen:
    """Asymptotic law Gamma(2^(L-1), 1/(n ln 2)) (shape, scale) under market efficiency.

    Args:
        n: number of observations.
        prefix_length: number L of symbols in a prefix.
    """
    if n < 1 or prefix_length < 1:
        raise ValueError("n and prefix_length must be positive")
    return gamma(a=2 ** (prefix_length - 1), scale=1.0 / (n * np.log(2)))


def critical_value(alpha: float | np.ndarray, n: int, prefix_length: int) -> float | np.ndarray:
    """Market information above which the null hypothesis is rejected at p-value alpha."""
    if np.any(np.asarray(alpha) <= 0) or np.any(np.asarray(alpha) >= 1):
        raise ValueError("alpha must lie strictly between 0 and 1")
    return null_distribution(n, prefix_length).isf(alpha)


def p_value(information: float | np.ndarray, n: int, prefix_length: int) -> float | np.ndarray:
    """Probability under the null of an estimate at least as large as `information`."""
    if np.any(np.asarray(information) < 0):
        raise ValueError("market information is nonnegative")
    return null_distribution(n, prefix_length).sf(information)


def efficiency_test(
    information: float | np.ndarray, n: int, prefix_length: int, alpha: float
) -> dict[str, float | np.ndarray]:
    """Test market efficiency (H0: every conditional probability equals 1/2).

    Args:
        information: estimated market information.
        n: number of observations of the null law.
        prefix_length: number L of symbols in a prefix.
        alpha: p-value level.

    Returns:
        Dictionary with keys "p_value", "critical_value" and "reject".
    """
    threshold = critical_value(alpha, n, prefix_length)
    return {
        "p_value": p_value(information, n, prefix_length),
        "critical_value": threshold,
        "reject": np.asarray(information) > threshold,
    }
