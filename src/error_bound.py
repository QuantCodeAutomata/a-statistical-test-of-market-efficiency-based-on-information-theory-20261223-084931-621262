"""Remainder R(t, n_j) of Theorem 2: asymptotic bound (equation (10)) and exact value."""

from math import comb, factorial

import numpy as np
from scipy.special import xlogy
from scipy.stats import binom


def lah_number(k: int, l: int) -> int:
    """Lah number L(k, l) = binom(k-1, l-1) k! / l! (Proposition 4)."""
    if not 1 <= l <= k:
        raise ValueError("Lah numbers need 1 <= l <= k")
    return comb(k - 1, l - 1) * factorial(k) // factorial(l)


def remainder_bound(
    n_j: np.ndarray, q: int, p_j: float, t: float, epsilon: float = 1.0
) -> np.ndarray:
    """Right-hand side of equation (10), an upper bound of |R(t, n_j)| for large n_j.

    Args:
        n_j: number(s) of occurrences of the prefix.
        q: integer Holder exponent, at least 2.
        p_j: prefix probability.
        t: argument of the characteristic function.
        epsilon: constant of Theorem 2 (1 gives the asymptotic expression).
    """
    if int(q) != q or q < 2:
        raise ValueError("q must be an integer of at least 2")
    n_j = np.asarray(n_j, dtype=float)
    if np.any(n_j <= 0):
        raise ValueError("n_j must be positive")
    base = abs(2**5 * t * p_j / (15 * np.log(2)))
    series = sum(base**l * lah_number(4, l) / (5 * q * l - 1) ** (1 / q) for l in range(1, 5))
    constant = epsilon / 96 * (q - 1) ** (1 - 1 / q) * (4 * q - 1) ** 3 * series
    return constant * n_j ** (-2 + 1 / (2 * q))


def _exponent(t: float, x: np.ndarray, p_j: float) -> np.ndarray:
    """Real phase of g_j(t, x) (equation (4)), with 0 log 0 = 0."""
    joint = xlogy(p_j * x, p_j * x) + xlogy(p_j * (1 - x), p_j * (1 - x))
    return t * (joint - xlogy(p_j, p_j / 2)) / np.log(2)


def g_function(t: float, x: np.ndarray, p_j: float) -> np.ndarray:
    """g_j(t, x) = exp(i t [p x log2(p x) + p(1-x) log2(p(1-x)) - p log2(p/2)])."""
    x = np.asarray(x, dtype=float)
    if np.any((x < 0) | (x > 1)):
        raise ValueError("x must lie in [0, 1]")
    return np.exp(1j * _exponent(t, x, p_j))


def exact_remainder(n_j: int, p_j: float, t: float) -> complex:
    """R(t, n_j) = E[g_j(t, X/n_j)] - 1 - i t p_j / (2 ln 2 n_j) with X ~ B(n_j, 1/2).

    E[g] - 1 is summed as pmf * (g - 1) with expm1 to limit cancellation.
    """
    if n_j < 1:
        raise ValueError("n_j must be a positive integer")
    successes = np.arange(n_j + 1)
    weights = binom.pmf(successes, n_j, 0.5)
    mean_minus_one = np.sum(weights * np.expm1(1j * _exponent(t, successes / n_j, p_j)))
    return complex(mean_minus_one - 1j * t * p_j / (2 * np.log(2) * n_j))
