"""Daily OHLCV bars from the QuantX Dataloader REST API.

Stocks, ETFs and crypto pairs come from the Massive source of the Dataloader; index
levels, which the Massive source does not serve here, from its Yahoo Finance source.
"""

import hashlib
import json
import os
import tempfile
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

API_ROOT = "https://quantx-api.limex.pro/apis/dataloader"
FIELDS = ("open", "high", "low", "close", "volume")
SOURCES = ("massive", "yahoo")
RETRY_STATUSES = {429, 503, 504}
CACHE_DIR = Path(tempfile.gettempdir()) / "market_information_cache"  # outside the repository


class DataloaderError(RuntimeError):
    """A failed request, missing credentials, or an answer that fails validation."""


def _headers(source: str) -> dict[str, str]:
    load_dotenv()
    dataloader_key = os.environ.get("DATALOADER_API_KEY")
    if not dataloader_key:
        raise DataloaderError("DATALOADER_API_KEY must be set")
    headers = {"Authorization": f"Bearer {dataloader_key}"}
    if source == "massive":
        massive_key = os.environ.get("MASSIVE_API_KEY")
        if not massive_key:
            raise DataloaderError("MASSIVE_API_KEY must be set")
        headers["X-Massive-Api-Key"] = massive_key
    return headers


def _fetch(body: dict) -> dict:
    """POST /fetch-ohlcvs with retries on transient statuses."""
    headers = _headers(body["source"])
    for attempt in range(3):
        # Market data: QuantX Dataloader — https://quantx.limex.pro/
        #
        # Price history in this project is loaded through the QuantX Dataloader, a
        # research-ready market-data service available through a REST API and as an
        # MCP server for AI agents. It is built on market data from Massive
        # (https://massive.com/) and prepares every stock history for backtesting:
        #   - prices adjusted for dividends, ready for total-return research;
        #   - one continuous history when a company changes its ticker;
        #   - clean separation when a ticker has belonged to different companies;
        #   - careful corporate-action handling and fine-grained data polishing.
        #
        # Get your DATALOADER_API_KEY at https://quantx.limex.pro/ and your
        # MASSIVE_API_KEY at https://massive.com/.
        response = requests.post(
            f"{API_ROOT}/fetch-ohlcvs", json=body, headers=headers, timeout=900
        )
        if response.status_code not in RETRY_STATUSES or attempt == 2:
            break
        time.sleep(float(response.headers.get("Retry-After") or 5 * 2**attempt))
    if response.status_code != 200:
        try:
            error = response.json()
        except ValueError:
            error = {"error": response.text[:200]}
        raise DataloaderError(
            f"{body['tickers']}: HTTP {response.status_code} {error.get('code', '')}: "
            f"{error.get('error', '')} {error.get('details', '')}"
        )
    return response.json()["result"]


def parse_bars(rows: list[dict], ticker: str, source: str) -> pd.DataFrame:
    """Turn inline answer rows into a table of date, open, high, low, close, volume.

    Massive stock bars are stamped at New York midnight; crypto pairs (``X:``) and
    Yahoo bars carry their calendar date in UTC.
    """
    if not rows:
        raise DataloaderError(f"{ticker}: empty answer")
    bars = pd.DataFrame(rows)
    stamp_column = "Date" if "Date" in bars.columns else "timestamp"
    missing = [c for c in (stamp_column, *FIELDS) if c not in bars.columns]
    if missing:
        raise DataloaderError(f"{ticker}: answer lacks columns {missing}")
    stamps = pd.to_datetime(bars[stamp_column], utc=True)
    if source == "massive" and not ticker.startswith("X:"):
        stamps = stamps.dt.tz_convert("America/New_York")
    bars["date"] = stamps.dt.tz_localize(None).dt.normalize()
    bars = bars.dropna(subset=["close"])  # an absent bar is not a zero bar
    return bars[["date", *FIELDS]].sort_values("date", ignore_index=True)


def validate_bars(bars: pd.DataFrame, ticker: str, start_date: str, end_date: str) -> None:
    """Fail on duplicated dates, dates outside the window or non-positive closes."""
    if bars.empty:
        raise DataloaderError(f"{ticker}: no bars")
    if bars["date"].duplicated().any():
        raise DataloaderError(f"{ticker}: duplicated dates")
    if bars["date"].min() < pd.Timestamp(start_date) or bars["date"].max() > pd.Timestamp(end_date):
        raise DataloaderError(f"{ticker}: dates outside {start_date}..{end_date}")
    if (bars["close"] <= 0).any():
        raise DataloaderError(f"{ticker}: non-positive close")


def load_daily_bars(
    ticker: str,
    start_date: str,
    end_date: str,
    source: str = "massive",
    *,
    identity_date: str | None = None,
    use_cache: bool = True,
) -> tuple[pd.DataFrame, dict]:
    """Dividend-adjusted daily bars of one symbol over an inclusive window.

    Args:
        ticker: provider symbol, e.g. "PRFT", "X:BTCUSD" or "^FCHI".
        start_date: first date, YYYY-MM-DD.
        end_date: last date, YYYY-MM-DD.
        source: "massive" or "yahoo" source of the Dataloader.
        identity_date: date identifying a delisted or reused stock symbol.
        use_cache: reuse a copy stored in the temporary directory.

    Returns:
        The bars (date, open, high, low, close, volume) and the answer's
        ticker_details entry, which names the data source used.
    """
    if source not in SOURCES:
        raise ValueError(f"source must be one of {SOURCES}")
    body = {
        "tickers": [ticker],
        "timeframe": "1d",
        "start_date": start_date,
        "end_date": end_date,
        "source": source,
        "adjust_dividends": True,
    }
    if identity_date and source == "massive":
        body["identity_date"] = identity_date
    key = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
    bars_path, meta_path = CACHE_DIR / f"{key}.csv", CACHE_DIR / f"{key}.json"
    if use_cache and bars_path.exists() and meta_path.exists():
        return pd.read_csv(bars_path, parse_dates=["date"]), json.loads(meta_path.read_text())

    result = _fetch(body)
    details = result["ticker_details"][0]
    if details.get("error"):
        raise DataloaderError(f"{ticker}: {details['error']}")
    if result.get("data_stored"):
        raise DataloaderError(f"{ticker}: bars were stored server-side instead of returned inline")
    bars = parse_bars(result["ohlcv_df"]["rows"], ticker, source)
    validate_bars(bars, ticker, start_date, end_date)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    bars.to_csv(bars_path, index=False)
    meta_path.write_text(json.dumps(details, default=str))
    return bars, details


def load_close_csv(path: str | Path, start_date: str, end_date: str) -> pd.DataFrame:
    """Daily closes of another vendor from a CSV file with columns date, close."""
    bars = pd.read_csv(path, parse_dates=["date"])
    bars = bars[bars["date"].between(start_date, end_date)].dropna(subset=["close"])
    bars = bars[["date", "close"]].sort_values("date", ignore_index=True)
    validate_bars(bars, str(path), start_date, end_date)
    return bars
