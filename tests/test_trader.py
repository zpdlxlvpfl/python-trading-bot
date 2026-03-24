"""Tests for Trader (backtester) using mocked data."""
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from tests.conftest import make_ohlcv
from trading_bot.config import Config
from trading_bot.strategy import MovingAverageCrossover, RSIStrategy
from trading_bot.trader import Trader


def _make_trader(strategy=None, capital=10_000.0):
    config = Config(
        symbols=["TEST"],
        initial_capital=capital,
        short_window=5,
        long_window=20,
        stop_loss_pct=0.02,
        take_profit_pct=0.05,
    )
    strat = strategy or MovingAverageCrossover(short_window=5, long_window=20)
    fetcher = MagicMock()
    fetcher.fetch.return_value = make_ohlcv(100)
    return Trader(config=config, strategy=strat, data_fetcher=fetcher)


def test_backtest_returns_dataframe():
    trader = _make_trader()
    result = trader.backtest("TEST")
    assert isinstance(result, pd.DataFrame)
    assert "portfolio_value" in result.columns


def test_backtest_portfolio_value_length():
    trader = _make_trader()
    df = make_ohlcv(100)
    trader.data_fetcher.fetch.return_value = df
    result = trader.backtest("TEST")
    assert len(result["portfolio_value"]) == 100


def test_backtest_portfolio_value_always_positive():
    trader = _make_trader()
    result = trader.backtest("TEST")
    assert (result["portfolio_value"] > 0).all()


def test_tick_buy_signal():
    trader = _make_trader()
    trader.tick("TEST", price=100.0, signal=1, timestamp=None)
    assert "TEST" in trader.portfolio.positions


def test_tick_sell_signal_after_buy():
    trader = _make_trader()
    trader.tick("TEST", price=100.0, signal=1, timestamp=None)
    trader.tick("TEST", price=110.0, signal=-1, timestamp=None)
    assert "TEST" not in trader.portfolio.positions


def test_tick_stop_loss_triggered():
    trader = _make_trader()
    trader.tick("TEST", price=100.0, signal=1, timestamp=None)
    # Price drops below stop-loss (2% below 100 = 98)
    trader.tick("TEST", price=97.0, signal=0, timestamp=None)
    assert "TEST" not in trader.portfolio.positions


def test_tick_take_profit_triggered():
    trader = _make_trader()
    trader.tick("TEST", price=100.0, signal=1, timestamp=None)
    # Price rises above take-profit (5% above 100 = 105)
    trader.tick("TEST", price=106.0, signal=0, timestamp=None)
    assert "TEST" not in trader.portfolio.positions


def test_rsi_strategy_backtest():
    config = Config(symbols=["TEST"], initial_capital=10_000.0, short_window=5, long_window=20)
    strat = RSIStrategy(period=14, oversold=30.0, overbought=70.0)
    fetcher = MagicMock()
    fetcher.fetch.return_value = make_ohlcv(100)
    trader = Trader(config=config, strategy=strat, data_fetcher=fetcher)
    result = trader.backtest("TEST")
    assert "portfolio_value" in result.columns
