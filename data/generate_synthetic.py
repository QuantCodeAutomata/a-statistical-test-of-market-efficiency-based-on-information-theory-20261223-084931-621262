"""Synthetic price-direction series of an efficient market (section 2, section 3.3)."""

import numpy as np


def generate_bernoulli_paths(
    n_paths: int, length: int, rng: np.random.Generator, probability: float = 0.5
) -> np.ndarray:
    """Draw i.i.d. Bernoulli price directions.

    Under market efficiency P(X_t = 1 | prefix) = 1/2; independent symbols with that
    probability are one process satisfying this null hypothesis.

    Args:
        n_paths: number of trajectories.
        length: number of symbols per trajectory.
        rng: seeded NumPy generator.
        probability: probability of a price increase.

    Returns:
        Array of shape (n_paths, length) with values in {0, 1} (uint8).
    """
    if n_paths < 1 or length < 1:
        raise ValueError("n_paths and length must be positive")
    if not 0.0 <= probability <= 1.0:
        raise ValueError("probability must lie in [0, 1]")
    return (rng.random((n_paths, length)) < probability).astype(np.uint8)
