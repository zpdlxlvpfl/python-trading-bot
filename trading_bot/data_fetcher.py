"""Market data retrieval using yfinance."""

from typing import Dict, Optional
import pandas as pd
import yfinance as yf

from .logger import get_logger

_log = get_logger(__name__)


class DataFetcher:
    """Download and cache OHLCV price data from Yahoo Finance.

    Args:
        interval: Bar interval (e.g. ``"1d"``, ``"1h"``).
    """

    def __init__(self, interval: str = "1d") -> None:
        self.interval = interval
        self._cache: Dict[str, pd.DataFrame] = {}

    def fetch(
        self,
        symbol: str,
        period: str = "1y",
        start: Optional[str] = None,
        end: Optional[str] = None,
    ) -> pd.DataFrame:
        """Download OHLCV data for *symbol*.

        Args:
            symbol: Ticker symbol (e.g. ``"AAPL"``).
            period: Look-back period string (``"1y"``, ``"6mo"``, …).
                Ignored when *start* is provided.
            start: Start date string ``"YYYY-MM-DD"``.
            end: End date string ``"YYYY-MM-DD"`` (defaults to today).

        Returns:
            A :class:`pandas.DataFrame` with columns
            ``['Open', 'High', 'Low', 'Close', 'Volume']`` and a
            :class:`pandas.DatetimeIndex`.

        Raises:
            ValueError: If no data is returned for the given symbol.
        """
        cache_key = f"{symbol}_{period}_{start}_{end}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        _log.info("Fetching data for %s (interval=%s)", symbol, self.interval)
        kwargs: Dict[str, str] = {"interval": self.interval}
        if start:
            kwargs["start"] = start
            if end:
                kwargs["end"] = end
        else:
            kwargs["period"] = period

        ticker = yf.Ticker(symbol)
        df = ticker.history(**kwargs)

        if df.empty:
            raise ValueError(f"No data returned for symbol '{symbol}'")

        # Keep only the standard OHLCV columns that are always present
        keep = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in df.columns]
        df = df[keep].copy()
        df.index = pd.to_datetime(df.index)
        # Remove timezone info to simplify downstream comparisons
        if df.index.tz is not None:
            df.index = df.index.tz_localize(None)

        self._cache[cache_key] = df
        _log.info("Fetched %d bars for %s", len(df), symbol)
        return df

    def clear_cache(self) -> None:
        """Clear the in-memory data cache."""
        self._cache.clear()
