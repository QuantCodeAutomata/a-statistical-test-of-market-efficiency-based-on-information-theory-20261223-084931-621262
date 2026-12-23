from pathlib import Path

import pandas as pd
import pytest

from data.data_loader import (
    DataloaderError,
    load_close_csv,
    load_daily_bars,
    parse_bars,
    validate_bars,
)

PRICE = {"open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 10.0}


@pytest.mark.parametrize(
    "ticker, source, stamp_column, stamp",
    [
        ("PRFT", "massive", "timestamp", "2021-03-02T05:00:00+00:00"),
        ("X:BTCUSD", "massive", "timestamp", "2021-03-02T00:00:00+00:00"),
        ("^FCHI", "yahoo", "Date", "2021-03-02T00:00:00+00:00"),
    ],
)
def test_bars_keep_their_calendar_date(ticker: str, source: str, stamp_column: str, stamp: str) -> None:
    bars = parse_bars([{stamp_column: stamp, **PRICE}], ticker, source)
    assert bars["date"].tolist() == [pd.Timestamp("2021-03-02")]


def test_empty_or_incomplete_answers_fail() -> None:
    with pytest.raises(DataloaderError):
        parse_bars([], "PRFT", "massive")
    with pytest.raises(DataloaderError):
        parse_bars([{"timestamp": "2021-03-02T05:00:00+00:00", "close": 1.0}], "PRFT", "massive")


@pytest.mark.parametrize(
    "dates, closes",
    [
        (["2021-03-02", "2021-03-02"], [1.0, 1.0]),
        (["2020-12-31"], [1.0]),
        (["2021-03-02"], [0.0]),
        ([], []),
    ],
)
def test_validation_fails_on_bad_bars(dates: list[str], closes: list[float]) -> None:
    bars = pd.DataFrame({"date": pd.to_datetime(dates), "close": closes})
    with pytest.raises(DataloaderError):
        validate_bars(bars, "X", "2021-01-01", "2021-12-31")


def test_close_csv_is_filtered_and_sorted(tmp_path: Path) -> None:
    path = tmp_path / "closes.csv"
    path.write_text("date,close\n2021-02-02,11\n2020-12-31,9\n2021-02-01,10\n2021-02-03,\n")
    bars = load_close_csv(path, "2021-01-01", "2021-12-31")
    assert bars["close"].tolist() == [10, 11]


def test_missing_credentials_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATALOADER_API_KEY", "")  # empty, so a local .env cannot refill it
    with pytest.raises(DataloaderError, match="DATALOADER_API_KEY"):
        load_daily_bars("PRFT", "2021-01-01", "2021-01-10", use_cache=False)


def test_unknown_source_fails() -> None:
    with pytest.raises(ValueError):
        load_daily_bars("PRFT", "2021-01-01", "2021-01-10", source="other")
