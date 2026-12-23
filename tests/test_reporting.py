import json
from pathlib import Path

import pandas as pd
import pytest

from src.reporting import save_table, verdict


@pytest.mark.parametrize(
    "value, paper, resolution, expected",
    [
        (10.9, 10.0, None, "reproduced"),
        (12.0, 10.0, None, "partially reproduced"),
        (15.1, 10.0, None, "not reproduced"),
        (-9.9, 10.0, None, "not reproduced"),
        (0.004, 0.0, 0.005, "reproduced"),
        (0.006, 0.0, 0.005, "not reproduced"),
        (0.0, 0.0, None, "reproduced"),
    ],
)
def test_verdict_thresholds(value: float, paper: float, resolution: float | None, expected: str) -> None:
    assert verdict(value, paper, resolution) == expected


def test_table_is_saved_as_csv_and_json(tmp_path: Path) -> None:
    table = pd.DataFrame({"model": ["a"], "value": [0.5]})
    save_table(table, "metrics", tmp_path)
    pd.testing.assert_frame_equal(pd.read_csv(tmp_path / "metrics.csv"), table)
    assert json.loads((tmp_path / "metrics.json").read_text()) == [{"model": "a", "value": 0.5}]
