"""Verdicts against the paper's values and writing of metric tables."""

from pathlib import Path

import pandas as pd


def verdict(value: float, paper: float, resolution: float | None = None) -> str:
    """Classify the agreement of a value with the paper's value.

    Args:
        value: replicated value.
        paper: value reported or read in the paper.
        resolution: precision of the paper's number, such as one pixel of a figure; a
            difference within it counts as agreement. Used for values close to zero.

    Returns:
        "reproduced" (within the resolution, or within 10% with the same sign),
        "not reproduced" (opposite sign or more than 50% away) or
        "partially reproduced".
    """
    difference = abs(value - paper)
    if resolution is not None and difference <= resolution:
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
