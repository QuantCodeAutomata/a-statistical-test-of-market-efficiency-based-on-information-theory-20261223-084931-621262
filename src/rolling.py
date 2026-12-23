"""Rolling-window efficiency test of daily price series (section 4)."""

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from src.gamma_test import critical_value, p_value
from src.market_information import market_information


def price_directions(close: pd.Series) -> pd.Series:
    """X_t = 1 if P_t - P_{t-1} > 0, else 0 (a zero return maps to 0); section 4."""
    if len(close) < 2:
        raise ValueError("at least two prices are needed")
    if close.isna().any():
        raise ValueError("close contains missing values")
    return (close.diff().iloc[1:] > 0).astype(np.uint8)


def rolling_market_information(close: pd.Series, window: int, prefix_length: int) -> pd.Series:
    """Estimate the market information on the last `window` returns at each date.

    The estimate at date t uses only the returns up to and including t; a window of
    `window` returns holds window - prefix_length (prefix, suffix) pairs.

    Args:
        close: closing prices indexed by date, in increasing order.
        window: number of daily returns of each window.
        prefix_length: number L of symbols in a prefix.

    Returns:
        Estimates indexed by the last date of each window.
    """
    if not close.index.is_monotonic_increasing or close.index.has_duplicates:
        raise ValueError("close must have a strictly increasing index")
    if window <= prefix_length:
        raise ValueError("window must exceed prefix_length")
    directions = price_directions(close)
    if len(directions) < window:
        raise ValueError(f"{len(directions)} returns are fewer than the window of {window}")
    windows = sliding_window_view(directions.to_numpy(), window)
    values = market_information(windows, prefix_length)
    return pd.Series(values, index=directions.index[window - 1:], name="market_information")


def rejection_summary(
    information: pd.Series, n: int, prefix_length: int, alphas: tuple[float, ...]
) -> dict[str, float]:
    """Number of estimation dates and share of dates rejecting efficiency per level.

    Args:
        information: rolling estimates indexed by date.
        n: number of observations of the asymptotic null law.
        prefix_length: number L of symbols in a prefix.
        alphas: p-value levels.

    Returns:
        Dictionary with "n_dates", "mean_information", "median_p_value" and one key
        "reject_pct_<level>" (percentage of dates) per confidence level.
    """
    if information.empty:
        raise ValueError("no estimates to summarise")
    summary = {
        "n_dates": int(information.size),
        "mean_information": float(information.mean()),
        "median_p_value": float(np.median(p_value(information.to_numpy(), n, prefix_length))),
    }
    for alpha in alphas:
        rejected = information > critical_value(alpha, n, prefix_length)
        summary[f"reject_pct_{confidence_label(alpha)}"] = float(100 * rejected.mean())
    return summary


def confidence_label(alpha: float) -> str:
    """Label of the confidence level 1 - alpha in percent, e.g. 0.001 -> "99.9"."""
    return f"{100 * (1 - alpha):g}"
