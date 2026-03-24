"""Tests for trading_bot.indicators."""
import numpy as np
import pandas as pd
import pytest

from tests.conftest import make_ohlcv, make_price_series
from trading_bot.indicators import Indicators


def test_sma_length_and_nan():
    prices = make_price_series(60)
    sma = Indicators.sma(prices, window=20)
    assert len(sma) == len(prices)
    # First (window - 1) values should be NaN
    assert sma.iloc[:19].isna().all()
    assert not sma.iloc[19:].isna().any()


def test_sma_known_value():
    prices = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    sma = Indicators.sma(prices, window=3)
    assert sma.iloc[2] == pytest.approx(2.0)
    assert sma.iloc[4] == pytest.approx(4.0)


def test_ema_no_nan_after_start():
    prices = make_price_series(50)
    ema = Indicators.ema(prices, window=10)
    # EMA with adjust=False produces values from index 0
    assert not ema.isna().any()


def test_rsi_bounds():
    prices = make_price_series(100)
    rsi = Indicators.rsi(prices, period=14)
    valid = rsi.dropna()
    assert (valid >= 0).all() and (valid <= 100).all()


def test_rsi_constant_price():
    prices = pd.Series([100.0] * 30)
    rsi = Indicators.rsi(prices, period=14)
    # All deltas are 0, RSI should be NaN or 50 (depends on 0/0 handling)
    valid = rsi.dropna()
    # If any valid values exist they should be NaN-safe (no inf)
    assert not np.isinf(valid).any()


def test_macd_columns():
    prices = make_price_series(100)
    macd_df = Indicators.macd(prices)
    assert set(macd_df.columns) == {"macd", "signal", "histogram"}
    assert len(macd_df) == len(prices)


def test_macd_histogram_equals_diff():
    prices = make_price_series(100)
    macd_df = Indicators.macd(prices)
    expected = macd_df["macd"] - macd_df["signal"]
    pd.testing.assert_series_equal(macd_df["histogram"], expected, check_names=False)


def test_bollinger_bands_columns():
    prices = make_price_series(60)
    bb = Indicators.bollinger_bands(prices, window=20)
    assert set(bb.columns) == {"upper", "middle", "lower"}


def test_bollinger_bands_ordering():
    prices = make_price_series(60)
    bb = Indicators.bollinger_bands(prices, window=20).dropna()
    assert (bb["upper"] >= bb["middle"]).all()
    assert (bb["middle"] >= bb["lower"]).all()


def test_atr_positive():
    df = make_ohlcv(60)
    atr = Indicators.atr(df, period=14)
    valid = atr.dropna()
    assert (valid > 0).all()
