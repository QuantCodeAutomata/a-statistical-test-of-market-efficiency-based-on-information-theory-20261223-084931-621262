"""Simulated and asymptotic gamma distributions of the market information (Figures 2 and 3).

Run from the repository root: python -m exp.exp1
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config
from src.gamma_test import null_distribution
from src.reporting import save_table, verdict
from src.simulation import ks_against_null, simulate_market_information


def distribution_metrics(values: np.ndarray, n: int, prefix_length: int) -> pd.DataFrame:
    """Simulated against asymptotic mean, variance, quantiles and density points."""
    law = null_distribution(n, prefix_length)
    rows = [
        ("mean", values.mean(), law.mean()),
        ("variance", values.var(ddof=1), law.var()),
    ]
    rows += [
        (f"quantile_{100 * level:g}%", np.quantile(values, level), law.ppf(level))
        for level in config.EXP1_QUANTILES
    ]
    table = pd.DataFrame(rows, columns=["metric", "simulated", "asymptotic"])
    table.insert(0, "n", n)
    table.insert(0, "L", prefix_length)
    table["ratio"] = table["simulated"] / table["asymptotic"]
    return table


def paper_comparison(
    values: np.ndarray, n: int, prefix_length: int, points: tuple[float, ...], paper: tuple[float, ...]
) -> pd.DataFrame:
    """Simulated CDF at the abscissae read on the paper's figure."""
    law = null_distribution(n, prefix_length)
    rows = []
    for point, reading in zip(points, paper):
        simulated = float(np.mean(values <= point))
        rows.append(
            {
                "L": prefix_length,
                "n": n,
                "x": point,
                "simulated_cdf": simulated,
                "asymptotic_cdf": float(law.cdf(point)),
                "paper_figure_cdf": reading,
                "verdict": verdict(simulated, reading),
            }
        )
    return pd.DataFrame(rows)


def plot_distribution(
    values: np.ndarray, n: int, prefix_length: int, upper: float, path: Path
) -> None:
    """Density (left) and CDF (right): asymptotic in black, simulated in grey."""
    law = null_distribution(n, prefix_length)
    grid = np.linspace(0.0, upper, 500)
    figure, (density_axis, cdf_axis) = plt.subplots(1, 2, figsize=(11, 4))
    density, edges = np.histogram(values, bins=config.EXP1_HIST_BINS, range=(0.0, upper))
    density = density / (values.size * np.diff(edges))  # normalised by all draws, not only the plotted
    density_axis.stairs(density, edges, fill=True, color="0.7", label="simulated")
    density_axis.plot(grid, law.pdf(grid), color="black", label="asymptotic gamma")
    density_axis.set(xlabel="market information", ylabel="probability density", xlim=(0, upper))
    ordered = np.sort(values)
    cdf_axis.step(
        np.concatenate(([0.0], ordered)),
        np.arange(values.size + 1) / values.size,
        where="post",
        color="0.6",
        linewidth=2.5,
        label="simulated",
    )
    cdf_axis.plot(grid, law.cdf(grid), color="black", label="asymptotic gamma")
    cdf_axis.set(xlabel="market information", ylabel="cumulative probability", xlim=(0, upper))
    for axis in (density_axis, cdf_axis):
        axis.legend()
    figure.suptitle(f"Market information under market efficiency, L = {prefix_length}, n = {n}")
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def main(results_dir: str = config.RESULTS_DIR) -> None:
    """Simulate both configurations, save metrics and figures."""
    rng = np.random.default_rng(config.RANDOM_SEED)
    out = Path(results_dir)
    out.mkdir(parents=True, exist_ok=True)
    readings = (
        (config.EXP1_PAPER_CDF_POINTS_L1, config.EXP1_PAPER_CDF_L1, "exp1_figure2.png"),
        (config.EXP1_PAPER_CDF_POINTS_L2, config.EXP1_PAPER_CDF_L2, "exp1_figure3.png"),
    )
    metrics, comparisons, fits = [], [], []
    for prefix_length, n, upper, (points, paper, figure_name) in zip(
        config.EXP1_PREFIX_LENGTHS, config.EXP1_SAMPLE_SIZES, config.EXP1_PLOT_UPPER, readings
    ):
        values = simulate_market_information(
            n, prefix_length, config.EXP1_N_TRAJECTORIES, rng, config.NULL_PROBABILITY
        )
        statistic, pvalue = ks_against_null(values, n, prefix_length)
        law = null_distribution(n, prefix_length)
        standard_error = values.std(ddof=1) / np.sqrt(values.size)
        fits.append(
            {
                "L": prefix_length,
                "n": n,
                "trajectories": values.size,
                "min_information": values.min(),
                "mean_minus_asymptotic_in_std_errors": (values.mean() - law.mean()) / standard_error,
                "ks_statistic": statistic,
                "ks_p_value": pvalue,
                "asymptotic_density_at_mode": float(law.pdf((2 ** (prefix_length - 1) - 1) * law.kwds["scale"])),
            }
        )
        metrics.append(distribution_metrics(values, n, prefix_length))
        comparisons.append(paper_comparison(values, n, prefix_length, points, paper))
        plot_distribution(values, n, prefix_length, upper, out / figure_name)

    save_table(pd.concat(metrics, ignore_index=True), "exp1_metrics", out)
    save_table(pd.DataFrame(fits), "exp1_fit", out)
    save_table(pd.concat(comparisons, ignore_index=True), "exp1_paper_comparison", out)


if __name__ == "__main__":
    main()
