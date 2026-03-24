"""Tests for trading_bot.config."""
import pytest
from trading_bot.config import Config


def test_default_config_is_valid():
    cfg = Config()
    cfg.validate()  # should not raise


def test_empty_symbols_raises():
    cfg = Config(symbols=[])
    with pytest.raises(ValueError, match="symbols"):
        cfg.validate()


def test_negative_capital_raises():
    cfg = Config(initial_capital=-1.0)
    with pytest.raises(ValueError, match="initial_capital"):
        cfg.validate()


def test_invalid_max_position_pct_raises():
    cfg = Config(max_position_pct=0.0)
    with pytest.raises(ValueError, match="max_position_pct"):
        cfg.validate()

    cfg2 = Config(max_position_pct=1.5)
    with pytest.raises(ValueError, match="max_position_pct"):
        cfg2.validate()


def test_short_window_ge_long_window_raises():
    cfg = Config(short_window=50, long_window=20)
    with pytest.raises(ValueError, match="short_window"):
        cfg.validate()

    cfg2 = Config(short_window=50, long_window=50)
    with pytest.raises(ValueError, match="short_window"):
        cfg2.validate()


def test_rsi_threshold_order_raises():
    cfg = Config(rsi_oversold=70.0, rsi_overbought=30.0)
    with pytest.raises(ValueError, match="RSI"):
        cfg.validate()


def test_negative_commission_raises():
    cfg = Config(commission_pct=-0.001)
    with pytest.raises(ValueError, match="commission_pct"):
        cfg.validate()
