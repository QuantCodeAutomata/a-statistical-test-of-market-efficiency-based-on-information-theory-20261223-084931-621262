"""Shared fixtures: a reduced slice of the 2021 market data, downloaded once per session."""

import os

import pandas as pd
import pytest
from dotenv import load_dotenv

from data.data_loader import load_daily_bars
from src import config

SLICE_START = "2021-01-01"
SLICE_END = "2021-07-30"
SLICE_SERIES = ("CAC 40", "Perficient", "BTC/USD")


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "market_data: needs the market-data APIs and their keys")


@pytest.fixture(scope="session")
def market_slice(request: pytest.FixtureRequest) -> dict[str, pd.Series]:
    """Closes of three assets of section 4 over the first seven months of 2021."""
    load_dotenv()
    missing = [k for k in ("DATALOADER_API_KEY", "MASSIVE_API_KEY") if not os.environ.get(k)]
    if missing:
        pytest.skip(f"market data needs {', '.join(missing)}")
    cache = request.config.cache.mkdir("market_slice")
    closes = {}
    for asset in SLICE_SERIES:
        position = config.EXP5_ASSETS.index(asset)
        path = cache / f"{position}_{SLICE_START}_{SLICE_END}.csv"
        if not path.exists():
            bars, _ = load_daily_bars(
                config.EXP5_TICKERS[position],
                SLICE_START,
                SLICE_END,
                config.EXP5_SOURCES[position],
                identity_date=config.EXP5_IDENTITY_DATE,
            )
            bars.to_csv(path, index=False)
        closes[asset] = pd.read_csv(path, parse_dates=["date"]).set_index("date")["close"]
    return closes
