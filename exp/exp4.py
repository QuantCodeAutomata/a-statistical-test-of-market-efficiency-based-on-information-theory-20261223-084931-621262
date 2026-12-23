"""Critical values of the market-efficiency test across n (Figure 5).

Run from the repository root: python -m exp.exp4
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config
from src.gamma_test import critical_value
from src.reporting import save_table, verdict


def critical_value_table(n_values: tuple[int, ...]) -> pd.DataFrame:
    """Critical market information per n and p-value level, with the p = 5%, 1%, 0.1% columns."""
    table = pd.DataFrame({"n": n_values})
    for alpha in config.EXP4_ALPHAS:
        table[f"critical_p{100 * alpha:g}%"] = [
            critical_value(alpha, n, config.EXP4_PREFIX_LENGTH) for n in n_values
        ]
    return table


def paper_comparison() -> pd.DataFrame:
    """Computed critical values next to the values measured on Figure 5."""
    readings = (config.EXP4_PAPER_CRIT_5, config.EXP4_PAPER_CRIT_1, config.EXP4_PAPER_CRIT_01)
    rows = []
    for alpha, paper_values in zip(config.EXP4_ALPHAS, readings):
        for n, paper in zip(config.EXP4_PAPER_N, paper_values):
            value = float(critical_value(alpha, n, config.EXP4_PREFIX_LENGTH))
            rows.append(
                {
                    "p_value": f"{100 * alpha:g}%",
                    "n": n,
                    "critical_value": value,
                    "paper_figure_value": paper,
                    "relative_difference": value / paper - 1,
                    "verdict": verdict(value, paper, config.EXP4_FIGURE_RESOLUTION),
                }
            )
    return pd.DataFrame(rows)


def plot_critical_values(path: Path) -> None:
    """Critical curves against n, lowest for p = 5% and highest for p = 0.1%."""
    n_grid = np.arange(config.EXP4_N_MIN, config.EXP4_N_MAX + 1)
    figure, axis = plt.subplots(figsize=(8, 5))
    for alpha, color in zip(config.EXP4_ALPHAS, ("0.6", "0.35", "black")):
        values = [critical_value(alpha, int(n), config.EXP4_PREFIX_LENGTH) for n in n_grid]
        axis.plot(n_grid, values, color=color, label=f"p-value {100 * alpha:g}%")
    axis.set(
        xlabel="n",
        ylabel="critical market information",
        title="Critical values of the test of market efficiency (L = 1)",
    )
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def main(results_dir: str = config.RESULTS_DIR) -> None:
    """Save the critical values, their comparison with the paper and Figure 5."""
    out = Path(results_dir)
    out.mkdir(parents=True, exist_ok=True)
    save_table(critical_value_table(config.EXP4_REPORT_N), "exp4_metrics", out)
    save_table(paper_comparison(), "exp4_paper_comparison", out)
    plot_critical_values(out / "exp4_figure5.png")


if __name__ == "__main__":
    main()
