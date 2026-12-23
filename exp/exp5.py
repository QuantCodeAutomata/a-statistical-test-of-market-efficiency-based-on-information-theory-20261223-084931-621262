"""Rolling-window test of weak-form efficiency on 2021 daily data (section 4, Figure 6).

Run from the repository root: python -m exp.exp5
Closes of another vendor (CSV with columns date, close) replace the downloaded
series of an asset with: python -m exp.exp5 --csv "Perficient=/path/closes.csv"
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from data.data_loader import load_close_csv, load_daily_bars
from src import config
from src.gamma_test import critical_value
from src.reporting import save_table, verdict
from src.rolling import confidence_label, rejection_summary, rolling_market_information


def load_closes(
    asset: str, ticker: str, source: str, csv_paths: dict[str, str]
) -> tuple[pd.Series, str]:
    """2021 closes of one series indexed by date, and the name of its data source."""
    if asset in csv_paths:
        bars = load_close_csv(csv_paths[asset], config.EXP5_START_DATE, config.EXP5_END_DATE)
        data_source = "csv"
    else:
        bars, details = load_daily_bars(
            ticker,
            config.EXP5_START_DATE,
            config.EXP5_END_DATE,
            source,
            identity_date=config.EXP5_IDENTITY_DATE,
        )
        data_source = details.get("data_source") or source
    return bars.set_index("date")["close"], data_source


def summarise(information: pd.Series) -> dict[str, float]:
    """Rejection shares of one rolling series under the null law of section 4."""
    return rejection_summary(
        information, config.EXP5_GAMMA_N, config.EXP5_PREFIX_LENGTH, config.EXP5_ALPHAS
    )


def asset_metrics(
    series: list[tuple[str, str, str]], csv_paths: dict[str, str]
) -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    """Rejection shares of every series and window convention.

    Args:
        series: (asset, ticker, Dataloader source) triples.
        csv_paths: assets whose closes are read from a local file.

    Returns:
        One row per series and window length, and the rolling estimates of the
        main window keyed by asset (used for the figure, never written to disk).
    """
    rows, main_window = [], {}
    for asset, ticker, source in series:
        closes, data_source = load_closes(asset, ticker, source, csv_paths)
        for window in (config.EXP5_WINDOW_RETURNS, config.EXP5_WINDOW_RETURNS_ALT):
            information = rolling_market_information(closes, window, config.EXP5_PREFIX_LENGTH)
            if window == config.EXP5_WINDOW_RETURNS:
                main_window[asset] = information
            rows.append(
                {
                    "asset": asset,
                    "symbol": "local file" if data_source == "csv" else ticker,
                    "data_source": data_source,
                    "window_returns": window,
                    "n_bars": int(closes.size),
                    "first_bar_date": closes.index[0].date().isoformat(),
                    "last_bar_date": closes.index[-1].date().isoformat(),
                    "zero_returns": int((closes.diff() == 0).sum()),
                    "first_estimate": information.index[0].date().isoformat(),
                    "paper_first_estimate": config.EXP5_PAPER_FIRST_DATES[
                        config.EXP5_ASSETS.index(asset)
                    ],
                    **summarise(information),
                }
            )
    return pd.DataFrame(rows), main_window


def paper_comparison(metrics: pd.DataFrame) -> pd.DataFrame:
    """Rejection shares next to those of section 4, for every series and window."""
    paper_by_alpha = (
        config.EXP5_PAPER_REJECT_95,
        config.EXP5_PAPER_REJECT_99,
        config.EXP5_PAPER_REJECT_999,
    )
    rows = []
    for _, row in metrics.iterrows():
        position = config.EXP5_ASSETS.index(row["asset"])
        for alpha, paper_values in zip(config.EXP5_ALPHAS, paper_by_alpha):
            paper = paper_values[position]
            if paper is None:
                continue
            label = confidence_label(alpha)
            value = row[f"reject_pct_{label}"]
            rows.append(
                {
                    "asset": row["asset"],
                    "symbol": row["symbol"],
                    "window_returns": row["window_returns"],
                    "confidence_pct": float(label),
                    "rejection_pct": value,
                    "paper_rejection_pct": paper,
                    "verdict": verdict(value, paper, config.EXP5_PAPER_RESOLUTION),
                }
            )
    return pd.DataFrame(rows)


def ranking_by_month(information: dict[str, pd.Series], assets: tuple[str, str]) -> pd.DataFrame:
    """Mean market information of two assets in the months the paper compares."""
    rows = []
    for month, label in ((6, "June"), (10, "late October")):
        row = {"period": label}
        for asset in assets:
            series = information[asset]
            selected = series[series.index.month == month]
            if label == "late October":
                selected = selected[selected.index.day >= 15]
            row[f"mean_information_{asset}"] = float(selected.mean())
        first, second = (row[f"mean_information_{asset}"] for asset in assets)
        row["higher"] = assets[0] if first > second else assets[1]
        row["paper_higher"] = assets[0] if label == "June" else assets[1]
        rows.append(row)
    return pd.DataFrame(rows)


def plot_information(information: dict[str, pd.Series], path: Path) -> None:
    """Figure 6: one panel per asset with the three critical values in grey."""
    figure, axes = plt.subplots(2, 2, figsize=(12, 8), sharey=True)
    critical = [
        critical_value(alpha, config.EXP5_GAMMA_N, config.EXP5_PREFIX_LENGTH)
        for alpha in config.EXP5_ALPHAS
    ]
    for axis, asset in zip(axes.ravel(), config.EXP5_ASSETS):
        series = information[asset]
        axis.plot(series.index, series.to_numpy(), color="black", label="market information")
        for alpha, value, style in zip(config.EXP5_ALPHAS, critical, ("-", "--", ":")):
            axis.axhline(
                value, color="grey", linestyle=style, label=f"{confidence_label(alpha)}% critical value"
            )
        axis.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        axis.set(title=asset, xlabel="2021", ylabel="market information")
    axes[0, 0].legend(fontsize=8)
    figure.suptitle(
        f"Rolling market information, L = 1, window of {config.EXP5_WINDOW_RETURNS} daily returns"
    )
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def parse_csv_arguments(entries: list[str]) -> dict[str, str]:
    """Turn "ASSET=PATH" entries into a mapping, rejecting unknown assets."""
    paths = {}
    for entry in entries:
        asset, separator, path = entry.partition("=")
        if not separator or asset not in config.EXP5_ASSETS:
            raise ValueError(f"--csv expects ASSET=PATH with ASSET in {config.EXP5_ASSETS}: {entry}")
        paths[asset] = path
    return paths


def main(results_dir: str = config.RESULTS_DIR, csv_paths: dict[str, str] | None = None) -> None:
    """Run the main and alternative series, save tables and Figure 6."""
    out = Path(results_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_paths = csv_paths or {}
    primary = list(zip(config.EXP5_ASSETS, config.EXP5_TICKERS, config.EXP5_SOURCES))
    metrics, information = asset_metrics(primary, csv_paths)
    save_table(metrics, "exp5_metrics", out)
    save_table(paper_comparison(metrics), "exp5_paper_comparison", out)
    alternative = list(
        zip(config.EXP5_ALT_ASSETS, config.EXP5_ALT_TICKERS, config.EXP5_ALT_SOURCES)
    )
    alternative_metrics, _ = asset_metrics(alternative, {})
    save_table(alternative_metrics, "exp5_alternative_series", out)
    save_table(paper_comparison(alternative_metrics), "exp5_alternative_comparison", out)
    save_table(ranking_by_month(information, ("CAC 40", "Perficient")), "exp5_ranking", out)
    plot_information(information, out / "exp5_figure6.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="append", default=[], metavar="ASSET=PATH")
    main(csv_paths=parse_csv_arguments(parser.parse_args().csv))
