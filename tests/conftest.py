"""Shared pytest fixtures and test helpers."""
import pandas as pd
import numpy as np
import pytest


def make_price_series(n: int = 100, start: float = 100.0, seed: int = 42) -> pd.Series:
    """Return a deterministic synthetic closing price series."""
    rng = np.random.default_rng(seed)
    returns = rng.normal(0.001, 0.02, n)
    prices = start * np.cumprod(1 + returns)
    dates = pd.date_range("2023-01-01", periods=n, freq="D")
    return pd.Series(prices, index=dates, name="Close")


def make_ohlcv(n: int = 100, start: float = 100.0, seed: int = 42) -> pd.DataFrame:
    """Return a deterministic synthetic OHLCV DataFrame."""
    rng = np.random.default_rng(seed)
    close = make_price_series(n=n, start=start, seed=seed)
    high = close * (1 + rng.uniform(0, 0.02, n))
    low = close * (1 - rng.uniform(0, 0.02, n))
    open_ = close * (1 + rng.uniform(-0.01, 0.01, n))
    volume = rng.integers(1_000_000, 10_000_000, n).astype(float)
    return pd.DataFrame(
        {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=close.index,
    )
