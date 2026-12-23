import numpy as np
import pandas as pd
import pytest

from src.market_information import market_information
from src.rolling import (
    confidence_label,
    price_directions,
    rejection_summary,
    rolling_market_information,
)


def prices(n: int, seed: int = 0) -> pd.Series:
    steps = np.random.default_rng(seed).normal(0, 0.01, n)
    return pd.Series(100 * np.exp(np.cumsum(steps)), index=pd.bdate_range("2021-01-04", periods=n))


def test_zero_return_maps_to_zero() -> None:
    close = pd.Series([10.0, 10.0, 11.0, 9.0], index=pd.bdate_range("2021-01-04", periods=4))
    assert price_directions(close).tolist() == [0, 1, 0]


def test_window_length_and_first_estimate_date() -> None:
    close = prices(150)
    estimates = rolling_market_information(close, 100, 1)
    assert estimates.size == 150 - 100
    assert estimates.index[0] == close.index[100]
    directions = price_directions(close).to_numpy()
    assert estimates.iloc[-1] == pytest.approx(market_information(directions[-100:], 1)[0])


def test_no_look_ahead() -> None:
    close = prices(150)
    changed = close.copy()
    changed.iloc[121:] = changed.iloc[121:].to_numpy()[::-1]
    before = rolling_market_information(close, 100, 1)
    after = rolling_market_information(changed, 100, 1)
    pd.testing.assert_series_equal(before.loc[: close.index[120]], after.loc[: close.index[120]])


@pytest.mark.parametrize(
    "close, window",
    [
        (prices(50), 100),
        (prices(120).iloc[::-1], 100),
        (pd.Series([1.0, np.nan, 2.0], index=pd.bdate_range("2021-01-04", periods=3)), 2),
        (prices(1), 2),
        (prices(10), 1),
    ],
)
def test_rejects_invalid_input(close: pd.Series, window: int) -> None:
    with pytest.raises(ValueError):
        rolling_market_information(close, window, 1)


def test_rejection_summary_counts_dates_above_each_critical_value() -> None:
    values = pd.Series([0.01, 0.05, 0.08, 0.2], index=pd.bdate_range("2021-06-01", periods=4))
    summary = rejection_summary(values, 100, 1, (0.05, 0.01, 0.001))
    assert summary["n_dates"] == 4
    assert summary["reject_pct_95"] == 75.0
    assert summary["reject_pct_99"] == 50.0
    assert summary["reject_pct_99.9"] == 25.0
    with pytest.raises(ValueError):
        rejection_summary(values.iloc[:0], 100, 1, (0.05,))


def test_confidence_labels() -> None:
    assert [confidence_label(a) for a in (0.05, 0.01, 0.001)] == ["95", "99", "99.9"]
