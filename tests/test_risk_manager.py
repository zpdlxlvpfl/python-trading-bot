"""Tests for trading_bot.risk_manager."""
import pytest
from trading_bot.config import Config
from trading_bot.risk_manager import RiskManager


@pytest.fixture
def rm():
    cfg = Config(
        initial_capital=10_000.0,
        max_position_pct=0.1,
        stop_loss_pct=0.02,
        take_profit_pct=0.05,
    )
    return RiskManager(cfg)


def test_position_size_basic(rm):
    # 10% of $10,000 = $1,000 available; at $50/share → 20 shares
    assert rm.position_size(capital=10_000.0, price=50.0) == 20


def test_position_size_insufficient_funds(rm):
    # Price exceeds max allocation
    assert rm.position_size(capital=100.0, price=10_000.0) == 0


def test_position_size_invalid_price(rm):
    with pytest.raises(ValueError):
        rm.position_size(capital=10_000.0, price=0.0)


def test_stop_loss_price(rm):
    assert rm.stop_loss_price(100.0) == pytest.approx(98.0)


def test_take_profit_price(rm):
    assert rm.take_profit_price(100.0) == pytest.approx(105.0)


def test_take_profit_disabled_returns_inf():
    cfg = Config(take_profit_pct=0.0)
    rm = RiskManager(cfg)
    assert rm.take_profit_price(100.0) == float("inf")


def test_should_stop_loss(rm):
    assert rm.should_stop_loss(100.0, 97.0) is True
    assert rm.should_stop_loss(100.0, 99.0) is False


def test_should_take_profit(rm):
    assert rm.should_take_profit(100.0, 106.0) is True
    assert rm.should_take_profit(100.0, 104.0) is False
