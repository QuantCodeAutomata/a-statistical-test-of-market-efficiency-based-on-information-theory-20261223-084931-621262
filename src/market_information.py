"""Estimator of the market information I^{L+1} (section 2, equations (1)-(3); section 3.1)."""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.stats import entropy


def suffix_counts(directions: np.ndarray, prefix_length: int) -> np.ndarray:
    """Count every (prefix, suffix) pattern in binary series.

    Args:
        directions: array of shape (length,) or (n_paths, length) with values in {0, 1}.
        prefix_length: number L of symbols in a prefix.

    Returns:
        Integer array of shape (n_paths, 2**L, 2); entry [k, i, s] is the number of
        windows of trajectory k with prefix i followed by symbol s.
    """
    paths = np.atleast_2d(np.asarray(directions))
    if paths.ndim != 2:
        raise ValueError("directions must be one- or two-dimensional")
    if prefix_length < 1:
        raise ValueError("prefix_length must be at least 1")
    if paths.shape[1] <= prefix_length:
        raise ValueError("each series needs more than prefix_length symbols")
    if not np.isin(paths, (0, 1)).all():
        raise ValueError("directions must contain only 0 and 1")

    n_paths = paths.shape[0]
    n_patterns = 2 ** (prefix_length + 1)
    weights = 2 ** np.arange(prefix_length, -1, -1)
    # Code of a window = 2 * prefix + suffix.
    codes = sliding_window_view(paths.astype(np.int64), prefix_length + 1, axis=1) @ weights
    offsets = np.arange(n_paths)[:, None] * n_patterns
    counts = np.bincount((codes + offsets).ravel(), minlength=n_paths * n_patterns)
    return counts.reshape(n_paths, 2**prefix_length, 2)


def market_information(directions: np.ndarray, prefix_length: int) -> np.ndarray:
    """Estimated market information 1 + H^L - H^{L+1} of binary series.

    H^L is the entropy of the prefix frequencies p_i and H^{L+1} the entropy of the joint
    frequencies p_i * pi_i and p_i * (1 - pi_i), both in bits with 0 log 0 = 0.

    Args:
        directions: array of shape (length,) or (n_paths, length) with values in {0, 1}.
        prefix_length: number L of symbols in a prefix.

    Returns:
        Array of shape (n_paths,) with the estimate of each series.
    """
    counts = suffix_counts(directions, prefix_length)
    prefix_entropy = entropy(counts.sum(axis=2), base=2, axis=1)
    joint_entropy = entropy(counts.reshape(counts.shape[0], -1), base=2, axis=1)
    information = 1.0 + prefix_entropy - joint_entropy
    assert np.all(information >= -1e-12), "Theorem 1: the market information is nonnegative"
    return np.clip(information, 0.0, None)
