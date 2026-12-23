"""Asymptotic bound of the remainder R(t, n_j) and its exact value (Figure 1).

Run from the repository root: python -m exp.exp3
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config
from src.error_bound import exact_remainder, remainder_bound
from src.reporting import save_table, verdict


def bound_curves(n_grid: np.ndarray) -> dict[int, np.ndarray]:
    """Bound of equation (10) on `n_grid` for every Holder exponent q."""
    return {
        q: remainder_bound(n_grid, q, config.EXP3_PROBABILITY, config.EXP3_T, config.EXP3_EPSILON)
        for q in config.EXP3_Q_VALUES
    }


def validation_table(n_grid: np.ndarray, curves: dict[int, np.ndarray], exact: np.ndarray) -> pd.DataFrame:
    """Per q: does the exact remainder stay below the bound, and the q ordering."""
    q_values = list(curves)
    rows = []
    for q in q_values:
        ratio = exact / curves[q]
        next_q = q + 1 if q + 1 in curves else None
        rows.append(
            {
                "q": q,
                "grid_points": n_grid.size,
                "share_exact_below_bound": float(np.mean(exact < curves[q])),
                "max_exact_over_bound": float(ratio.max()),
                "min_exact_over_bound": float(ratio.min()),
                "share_below_bound_of_next_q": (
                    None if next_q is None else float(np.mean(curves[q] < curves[next_q]))
                ),
                "decay_exponent_fitted": float(np.polyfit(np.log(n_grid), np.log(curves[q]), 1)[0]),
                "decay_exponent_equation_10": -2 + 1 / (2 * q),
            }
        )
    return pd.DataFrame(rows)


def paper_comparison(curves: dict[int, np.ndarray], n_grid: np.ndarray) -> pd.DataFrame:
    """Bounds at the reported n_j next to the values measured on Figure 1."""
    readings = dict(
        zip(
            config.EXP3_Q_VALUES,
            (
                config.EXP3_PAPER_BOUND_Q2,
                config.EXP3_PAPER_BOUND_Q3,
                config.EXP3_PAPER_BOUND_Q4,
                config.EXP3_PAPER_BOUND_Q5,
            ),
        )
    )
    rows = []
    for q, paper_values in readings.items():
        for n, paper in zip(config.EXP3_REPORT_N, paper_values):
            value = float(curves[q][np.searchsorted(n_grid, n)])
            rows.append(
                {
                    "q": q,
                    "n_j": n,
                    "bound": value,
                    "paper_figure_bound": paper,
                    "verdict": verdict(value, paper, config.EXP3_FIGURE_RESOLUTION),
                }
            )
    return pd.DataFrame(rows)


def plot_bounds(
    n_grid: np.ndarray, curves: dict[int, np.ndarray], exact: np.ndarray | None, path: Path
) -> None:
    """Bound curves; with `exact`, on a log scale together with |R| computed exactly."""
    figure, axis = plt.subplots(figsize=(8, 5))
    for q, values in curves.items():
        axis.plot(n_grid, values, label=f"bound, q = {q}")
    if exact is not None:
        axis.plot(n_grid, exact, color="black", linestyle="--", label="exact |R|")
        axis.set_yscale("log")
    axis.set(
        xlabel="$n_j$",
        ylabel="upper bound of |R(t, $n_j$)|",
        title=f"Remainder of Theorem 2, p = {config.EXP3_PROBABILITY}, t = {config.EXP3_T:g}",
    )
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def main(results_dir: str = config.RESULTS_DIR) -> None:
    """Evaluate bounds and exact remainder, save tables and figures."""
    out = Path(results_dir)
    out.mkdir(parents=True, exist_ok=True)
    n_grid = np.arange(config.EXP3_N_MIN, config.EXP3_N_MAX + 1)
    curves = bound_curves(n_grid)
    exact = np.array(
        [abs(exact_remainder(int(n), config.EXP3_PROBABILITY, config.EXP3_T)) for n in n_grid]
    )
    report = pd.DataFrame({"n_j": config.EXP3_REPORT_N})
    positions = np.searchsorted(n_grid, config.EXP3_REPORT_N)
    for q, values in curves.items():
        report[f"bound_q{q}"] = values[positions]
    report["exact_abs_remainder"] = exact[positions]
    save_table(report, "exp3_metrics", out)
    save_table(validation_table(n_grid, curves, exact), "exp3_validation", out)
    save_table(paper_comparison(curves, n_grid), "exp3_paper_comparison", out)
    plot_bounds(n_grid, curves, None, out / "exp3_figure1.png")
    plot_bounds(n_grid, curves, exact, out / "exp3_exact_vs_bound.png")


if __name__ == "__main__":
    main()
