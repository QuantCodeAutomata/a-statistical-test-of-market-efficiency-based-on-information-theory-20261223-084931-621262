import numpy as np
import pytest

from src.market_information import market_information, suffix_counts


def brute_force_information(series: np.ndarray, prefix_length: int) -> float:
    """1 + H^L - H^{L+1} written directly from p_i and pi_i (section 2)."""
    windows = [tuple(series[s : s + prefix_length + 1]) for s in range(len(series) - prefix_length)]
    total = len(windows)
    prefix_entropy, joint_entropy = 0.0, 0.0
    for prefix in {w[:-1] for w in windows}:
        suffixes = [w[-1] for w in windows if w[:-1] == prefix]
        p_i, pi_i = len(suffixes) / total, sum(suffixes) / len(suffixes)
        prefix_entropy -= p_i * np.log2(p_i)
        for joint in (p_i * pi_i, p_i * (1 - pi_i)):
            if joint > 0:
                joint_entropy -= joint * np.log2(joint)
    return 1 + prefix_entropy - joint_entropy


@pytest.mark.parametrize("prefix_length", [1, 2, 3])
@pytest.mark.parametrize("length", [8, 50, 500])
def test_matches_direct_formula(prefix_length: int, length: int) -> None:
    series = np.random.default_rng(length + prefix_length).integers(0, 2, length)
    estimate = market_information(series, prefix_length)[0]
    assert estimate == pytest.approx(brute_force_information(series, prefix_length), abs=1e-12)


def test_counts_of_known_series() -> None:
    counts = suffix_counts(np.array([1, 1, 0, 1]), 1)
    # Pairs (1,1), (1,0), (0,1).
    assert counts.tolist() == [[[0, 1], [1, 1]]]


def test_zero_when_every_conditional_probability_is_half() -> None:
    # Pairs of 0 0 1 1 0: (0,0), (0,1), (1,1), (1,0).
    assert market_information(np.array([0, 0, 1, 1, 0]), 1)[0] == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("series", [[0, 1] * 20, [1] * 30, [0] * 30, [1, 0]])
def test_one_bit_for_fully_predictable_series(series: list[int]) -> None:
    assert market_information(np.array(series), 1)[0] == pytest.approx(1.0, abs=1e-3)


def test_nonnegative_and_at_most_one_bit() -> None:
    paths = np.random.default_rng(1).integers(0, 2, (500, 20))
    values = market_information(paths, 2)
    assert values.shape == (500,)
    assert np.all((values >= 0) & (values <= 1 + 1e-12))


@pytest.mark.parametrize(
    "series, prefix_length",
    [([0, 1, 2], 1), ([1], 1), ([], 1), ([0, 1, 0], 0), ([0.5, 1.0, 0.0], 1)],
)
def test_rejects_invalid_input(series: list[float], prefix_length: int) -> None:
    with pytest.raises(ValueError):
        market_information(np.array(series), prefix_length)
