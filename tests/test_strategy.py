"""Tests for trading strategies."""
import pandas as pd
import pytest

from tests.conftest import make_ohlcv
from trading_bot.strategy import MovingAverageCrossover, RSIStrategy


class TestMovingAverageCrossover:
    def test_output_has_signal_column(self):
        df = make_ohlcv(100)
        strat = MovingAverageCrossover(short_window=10, long_window=30)
        result = strat.generate_signals(df)
        assert "signal" in result.columns

    def test_signal_values_are_valid(self):
        df = make_ohlcv(100)
        strat = MovingAverageCrossover(short_window=10, long_window=30)
        result = strat.generate_signals(df)
        assert result["signal"].isin([-1, 0, 1]).all()

    def test_sma_columns_present(self):
        df = make_ohlcv(100)
        strat = MovingAverageCrossover(short_window=10, long_window=30)
        result = strat.generate_signals(df)
        assert "sma_short" in result.columns
        assert "sma_long" in result.columns

    def test_invalid_windows_raise(self):
        with pytest.raises(ValueError):
            MovingAverageCrossover(short_window=50, long_window=20)
        with pytest.raises(ValueError):
            MovingAverageCrossover(short_window=50, long_window=50)

    def test_buy_signal_when_short_crosses_above_long(self):
        """Construct a price series that forces a clear golden cross."""
        # Prices go down then sharply up so short SMA crosses above long SMA
        prices = [100.0] * 30 + [90.0] * 20 + [120.0] * 50
        df = pd.DataFrame(
            {"Open": prices, "High": prices, "Low": prices, "Close": prices, "Volume": [1e6] * 100},
            index=pd.date_range("2023-01-01", periods=100, freq="D"),
        )
        strat = MovingAverageCrossover(short_window=5, long_window=20)
        result = strat.generate_signals(df)
        assert (result["signal"] == 1).any(), "Expected at least one buy signal"


class TestRSIStrategy:
    def test_output_has_signal_column(self):
        df = make_ohlcv(100)
        strat = RSIStrategy()
        result = strat.generate_signals(df)
        assert "signal" in result.columns

    def test_signal_values_are_valid(self):
        df = make_ohlcv(100)
        strat = RSIStrategy()
        result = strat.generate_signals(df)
        assert result["signal"].isin([-1, 0, 1]).all()

    def test_rsi_column_present(self):
        df = make_ohlcv(100)
        strat = RSIStrategy()
        result = strat.generate_signals(df)
        assert "rsi" in result.columns

    def test_invalid_thresholds_raise(self):
        with pytest.raises(ValueError):
            RSIStrategy(oversold=70.0, overbought=30.0)

    def test_oversold_triggers_buy(self):
        """Force RSI below 30 by creating a strongly declining price series."""
        prices = [100.0 - i * 1.5 for i in range(80)]  # strong downtrend
        df = pd.DataFrame(
            {"Open": prices, "High": prices, "Low": prices, "Close": prices, "Volume": [1e6] * 80},
            index=pd.date_range("2023-01-01", periods=80, freq="D"),
        )
        strat = RSIStrategy(oversold=40.0, overbought=70.0)
        result = strat.generate_signals(df)
        assert (result["signal"] == 1).any(), "Expected buy signal in strong downtrend"
