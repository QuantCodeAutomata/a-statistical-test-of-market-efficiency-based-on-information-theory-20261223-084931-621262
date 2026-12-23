"""Kolmogorov-Smirnov distance to the asymptotic gamma law across n (Figure 4).

Run from the repository root: python -m exp.exp2
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import kstwo

from src import config
from src.reporting import save_table, verdict
from src.simulation import ks_against_null, ks_critical_values, simulate_market_information


def level_label(p_value: float) -> str:
    """Label of a p-value level in percent, e.g. 0.001 -> "0.1%"."""
    return f"{100 * p_value:g}%"


def ks_across_sample_sizes(
    sample_sizes: tuple[int, ...], n_trajectories: int, n_seeds: int, seed: int
) -> pd.DataFrame:
    """KS distance for one reference run and for independent repetitions.

    Args:
        sample_sizes: grid of n.
        n_trajectories: simulated trajectories per n.
        n_seeds: number of independent repetitions.
        seed: seed of the reference run and of the repetitions.

    Returns:
        One row per n with the reference D and p-value, the median and the 2.5 % and
        97.5 % quantiles of D over the repetitions, and the share of repetitions
        rejected at each p-value level.
    """
    critical = ks_critical_values(config.EXP2_P_VALUES, n_trajectories)
    reference_rng = np.random.default_rng(seed)
    streams = np.random.SeedSequence(seed).spawn(n_seeds)
    repetitions = np.empty((n_seeds, len(sample_sizes)))
    for i, stream in enumerate(streams):
        rng = np.random.default_rng(stream)
        for j, n in enumerate(sample_sizes):
            values = simulate_market_information(
                n, config.EXP2_PREFIX_LENGTH, n_trajectories, rng, config.NULL_PROBABILITY
            )
            repetitions[i, j] = ks_against_null(values, n, config.EXP2_PREFIX_LENGTH)[0]
    rows = []
    for j, n in enumerate(sample_sizes):
        values = simulate_market_information(
            n, config.EXP2_PREFIX_LENGTH, n_trajectories, reference_rng, config.NULL_PROBABILITY
        )
        statistic, pvalue = ks_against_null(values, n, config.EXP2_PREFIX_LENGTH)
        row = {
            "n": n,
            "ks_statistic": statistic,
            "ks_p_value": pvalue,
            "median_ks_statistic": float(np.median(repetitions[:, j])),
            "ks_statistic_q2.5": float(np.quantile(repetitions[:, j], 0.025)),
            "ks_statistic_q97.5": float(np.quantile(repetitions[:, j], 0.975)),
        }
        for level, threshold in zip(config.EXP2_P_VALUES, critical):
            row[f"rejection_frequency_{level_label(level)}"] = float(
                np.mean(repetitions[:, j] > threshold)
            )
        rows.append(row)
    return pd.DataFrame(rows)


def first_n_below(table: pd.DataFrame, column: str, threshold: float) -> int | None:
    """Smallest n from which `column` stays at or below `threshold` on the grid."""
    above = table.index[table[column] > threshold]
    start = 0 if len(above) == 0 else above.max() + 1
    return None if start >= len(table) else int(table.loc[start, "n"])


def thresholds_table(table: pd.DataFrame, n_trajectories: int) -> pd.DataFrame:
    """Critical distances, the paper's drawn lines and the n from which D stays below."""
    critical = ks_critical_values(config.EXP2_P_VALUES, n_trajectories)
    rows = []
    for level, threshold, drawn in zip(config.EXP2_P_VALUES, critical, config.EXP2_PAPER_LINES):
        rows.append(
            {
                "p_value": level_label(level),
                "critical_distance": threshold,
                "paper_figure_line": drawn,
                "p_value_of_paper_line": float(kstwo(n_trajectories).sf(drawn)),
                "verdict_line": verdict(float(threshold), drawn),
                "not_rejected_from_n_reference": first_n_below(table, "ks_statistic", threshold),
                "not_rejected_from_n_median": first_n_below(table, "median_ks_statistic", threshold),
                "not_rejected_from_n_paper_line": first_n_below(table, "median_ks_statistic", drawn),
            }
        )
    return pd.DataFrame(rows).astype(
        {c: "Int64" for c in ("not_rejected_from_n_reference", "not_rejected_from_n_median", "not_rejected_from_n_paper_line")}
    )


def paper_comparison(table: pd.DataFrame) -> pd.DataFrame:
    """Median and reference distances next to the values read on Figure 4."""
    merged = pd.DataFrame(
        {"n": config.EXP2_PAPER_SAMPLE_SIZES, "paper_figure_ks": config.EXP2_PAPER_KS}
    ).merge(
        table[["n", "ks_statistic", "median_ks_statistic", "ks_statistic_q2.5", "ks_statistic_q97.5"]],
        on="n",
        how="inner",
    )
    merged["paper_within_95pct_of_runs"] = merged["paper_figure_ks"].between(
        merged["ks_statistic_q2.5"], merged["ks_statistic_q97.5"]
    )
    merged["verdict_reference"] = [
        verdict(v, p) for v, p in zip(merged["ks_statistic"], merged["paper_figure_ks"])
    ]
    merged["verdict_median"] = [
        verdict(v, p) for v, p in zip(merged["median_ks_statistic"], merged["paper_figure_ks"])
    ]
    return merged


def plot_ks(table: pd.DataFrame, n_trajectories: int, path: Path) -> None:
    """D against n with the three critical lines and the paper's readings."""
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.plot(table["n"], table["ks_statistic"], "ko-", label="D, reference seed")
    axis.plot(table["n"], table["median_ks_statistic"], "s--", color="0.5", label="D, median over seeds")
    axis.plot(config.EXP2_PAPER_SAMPLE_SIZES, config.EXP2_PAPER_KS, "x", color="tab:blue", label="paper, Figure 4")
    critical = ks_critical_values(config.EXP2_P_VALUES, n_trajectories)
    for level, threshold, style in zip(config.EXP2_P_VALUES, critical, (":", "--", "-.")):
        axis.axhline(threshold, color="tab:red", linestyle=style, label=f"p-value {level_label(level)}")
    axis.set(
        xlabel="n",
        ylabel="Kolmogorov-Smirnov statistic D",
        title=f"Distance to the asymptotic gamma law ({n_trajectories} trajectories, L = 1)",
    )
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def main(results_dir: str = config.RESULTS_DIR) -> None:
    """Run the grid of n, save tables and Figure 4."""
    out = Path(results_dir)
    out.mkdir(parents=True, exist_ok=True)
    table = ks_across_sample_sizes(
        config.EXP2_SAMPLE_SIZES, config.EXP2_N_TRAJECTORIES, config.EXP2_N_SEEDS, config.RANDOM_SEED
    )
    save_table(table, "exp2_metrics", out)
    save_table(thresholds_table(table, config.EXP2_N_TRAJECTORIES), "exp2_thresholds", out)
    save_table(paper_comparison(table), "exp2_paper_comparison", out)
    plot_ks(table, config.EXP2_N_TRAJECTORIES, out / "exp2_figure4.png")


if __name__ == "__main__":
    main()
