"""Verdicts against the paper's values and writing of metric tables."""

from pathlib import Path

import pandas as pd


def verdict(value: float, paper: float, decimals: int | None = None) -> str:
    """Classify the agreement of a value with the paper's value.

    Args:
        value: replicated value.
        paper: value reported or read in the paper.
        decimals: number of decimals of the paper's number; a difference within its
            rounding counts as agreement. Used for values close to zero.

    Returns:
        "reproduced" (within the rounding, or within 10% with the same sign),
        "not reproduced" (opposite sign or more than 50% away) or
        "partially reproduced".
    """
    difference = abs(value - paper)
    if decimals is not None and difference <= 0.5 * 10.0**-decimals:
        return "reproduced"
    if value * paper < 0 or difference > 0.5 * abs(paper):
        return "not reproduced"
    if difference <= 0.1 * abs(paper):
        return "reproduced"
    return "partially reproduced"


def save_table(table: pd.DataFrame, name: str, results_dir: str | Path) -> None:
    """Write an aggregate table as `<name>.csv` and `<name>.json` and print it."""
    directory = Path(results_dir)
    directory.mkdir(parents=True, exist_ok=True)
    table.to_csv(directory / f"{name}.csv", index=False, float_format="%.6g")
    table.to_json(directory / f"{name}.json", orient="records", indent=2, double_precision=8)
    print(f"\n{name}\n{table.to_string(index=False)}")
