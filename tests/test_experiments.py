"""Integration tests of the experiment scripts."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from exp import exp1, exp2, exp3, exp4, exp5
from src import config
from src.rolling import rolling_market_information


def test_exp1_simulation_agrees_with_gamma_law(tmp_path: Path) -> None:
    exp1.main(str(tmp_path))
    fit = pd.read_csv(tmp_path / "exp1_fit.csv")
    assert (fit["min_information"] >= 0).all()
    assert (fit["mean_minus_asymptotic_in_std_errors"].abs() < 4).all()
    comparison = pd.read_csv(tmp_path / "exp1_paper_comparison.csv")
    assert (comparison["simulated_cdf"] - comparison["asymptotic_cdf"]).abs().max() < 0.05
    assert list(tmp_path.glob("*.png"))


def test_exp2_distance_falls_with_n(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config, "EXP2_N_SEEDS", 3)
    exp2.main(str(tmp_path))
    table = pd.read_csv(tmp_path / "exp2_metrics.csv").set_index("n")
    assert table.loc[10, "median_ks_statistic"] > table.loc[100, "median_ks_statistic"]
    assert table.loc[100, "median_ks_statistic"] > table.loc[1000, "median_ks_statistic"] - 0.01
    assert (tmp_path / "exp2_figure4.png").exists()


def test_exp2_first_n_below_ignores_isolated_dips() -> None:
    table = pd.DataFrame({"n": [10, 20, 30, 40], "d": [0.1, 0.01, 0.1, 0.01]})
    assert exp2.first_n_below(table, "d", 0.05) == 40
    assert exp2.first_n_below(table, "d", 0.001) is None
    assert exp2.first_n_below(table, "d", 0.5) == 10


def test_exp3_bounds_cover_the_exact_remainder(tmp_path: Path) -> None:
    exp3.main(str(tmp_path))
    validation = pd.read_csv(tmp_path / "exp3_validation.csv")
    assert (validation["share_exact_below_bound"] == 1).all()
    assert (tmp_path / "exp3_figure1.png").exists()


def test_exp4_curves_are_ordered(tmp_path: Path) -> None:
    exp4.main(str(tmp_path))
    table = pd.read_csv(tmp_path / "exp4_metrics.csv")
    assert (table["critical_p5%"] < table["critical_p1%"]).all()
    assert (table["critical_p1%"] < table["critical_p0.1%"]).all()
    assert table["critical_p5%"].is_monotonic_decreasing


def write_closes(path: Path, closes: pd.Series) -> None:
    pd.DataFrame({"date": closes.index, "close": closes.to_numpy()}).to_csv(path, index=False)


def test_exp5_pipeline_on_local_files(tmp_path: Path) -> None:
    rng = np.random.default_rng(11)
    dates = pd.bdate_range(config.EXP5_START_DATE, config.EXP5_END_DATE)
    csv_paths = {}
    for position, asset in enumerate(config.EXP5_ASSETS):
        closes = pd.Series(100 + np.cumsum(rng.normal(size=dates.size)), index=dates)
        csv_paths[asset] = str(tmp_path / f"{position}.csv")
        write_closes(Path(csv_paths[asset]), closes)
    series = list(zip(config.EXP5_ASSETS, config.EXP5_TICKERS, config.EXP5_SOURCES))
    metrics, information = exp5.asset_metrics(series, csv_paths)
    assert len(metrics) == 2 * len(config.EXP5_ASSETS)
    assert (metrics["n_dates"] == dates.size - metrics["window_returns"]).all()
    assert (metrics["symbol"] == "local file").all()
    comparison = exp5.paper_comparison(metrics)
    assert set(comparison["asset"]) == set(config.EXP5_ASSETS)
    ranking = exp5.ranking_by_month(information, ("CAC 40", "Perficient"))
    assert ranking["period"].tolist() == ["June", "late October"]
    exp5.plot_information(information, tmp_path / "figure.png")
    assert (tmp_path / "figure.png").exists()


def test_exp5_csv_argument_parsing() -> None:
    assert exp5.parse_csv_arguments(["Perficient=/tmp/a.csv"]) == {"Perficient": "/tmp/a.csv"}
    with pytest.raises(ValueError):
        exp5.parse_csv_arguments(["Unknown=/tmp/a.csv"])


@pytest.mark.market_data
def test_exp5_real_series_have_their_own_calendars(market_slice: dict[str, pd.Series]) -> None:
    counts = {asset: closes.size for asset, closes in market_slice.items()}
    assert counts["BTC/USD"] > counts["CAC 40"] >= counts["Perficient"] > 130
    assert (market_slice["BTC/USD"].index.dayofweek >= 5).any()
    assert (market_slice["CAC 40"].index.dayofweek < 5).all()


@pytest.mark.market_data
def test_exp5_estimates_on_real_data_use_past_returns_only(market_slice: dict[str, pd.Series]) -> None:
    window = 40
    for closes in market_slice.values():
        full = rolling_market_information(closes, window, 1)
        truncated = rolling_market_information(closes.iloc[:-20], window, 1)
        assert full.size == closes.size - window
        assert full.index[0] == closes.index[window]
        assert ((full >= 0) & (full <= 1)).all()
        pd.testing.assert_series_equal(full.iloc[: truncated.size], truncated)


@pytest.mark.market_data
def test_exp5_summary_on_real_data_is_ordered_by_level(market_slice: dict[str, pd.Series]) -> None:
    for closes in market_slice.values():
        summary = exp5.summarise(rolling_market_information(closes, config.EXP5_WINDOW_RETURNS, 1))
        assert 0 <= summary["reject_pct_99.9"] <= summary["reject_pct_99"]
        assert summary["reject_pct_99"] <= summary["reject_pct_95"] <= 100
