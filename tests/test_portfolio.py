"""Tests for trading_bot.portfolio."""
import pytest
from trading_bot.portfolio import Portfolio


@pytest.fixture
def port():
    return Portfolio(initial_capital=10_000.0)


def test_initial_state(port):
    assert port.cash == 10_000.0
    assert port.positions == {}
    assert port.trades == []


def test_buy_reduces_cash(port):
    port.buy("AAPL", shares=10, price=100.0, timestamp=None, stop_loss=95.0, take_profit=110.0, commission_pct=0.0)
    assert port.cash == pytest.approx(9_000.0)
    assert "AAPL" in port.positions
    assert port.positions["AAPL"].shares == 10


def test_buy_insufficient_funds(port):
    result = port.buy("AAPL", shares=1000, price=200.0, timestamp=None, stop_loss=190.0, take_profit=220.0, commission_pct=0.0)
    assert result is None
    assert "AAPL" not in port.positions


def test_sell_increases_cash(port):
    port.buy("AAPL", shares=10, price=100.0, timestamp=None, stop_loss=95.0, take_profit=110.0, commission_pct=0.0)
    port.sell("AAPL", shares=10, price=120.0, timestamp=None, commission_pct=0.0)
    assert port.cash == pytest.approx(10_000.0 - 1_000.0 + 1_200.0)
    assert "AAPL" not in port.positions


def test_sell_no_position_returns_none(port):
    result = port.sell("AAPL", shares=10, price=100.0, timestamp=None)
    assert result is None


def test_total_value(port):
    port.buy("AAPL", shares=10, price=100.0, timestamp=None, stop_loss=95.0, take_profit=110.0, commission_pct=0.0)
    # Cash is $9,000; 10 shares at current price $110 = $1,100
    assert port.total_value({"AAPL": 110.0}) == pytest.approx(10_100.0)


def test_total_return(port):
    port.buy("AAPL", shares=10, price=100.0, timestamp=None, stop_loss=95.0, take_profit=110.0, commission_pct=0.0)
    # position at 110 → total 10,100 / 10,000 - 1 = 1 %
    ret = port.total_return({"AAPL": 110.0})
    assert ret == pytest.approx(0.01)


def test_realised_pnl(port):
    port.buy("AAPL", shares=10, price=100.0, timestamp=None, stop_loss=95.0, take_profit=110.0, commission_pct=0.0)
    port.sell("AAPL", shares=10, price=120.0, timestamp=None, commission_pct=0.0)
    # Profit = (120 - 100) * 10 = $200 (no commission in this test)
    assert port.realised_pnl() == pytest.approx(200.0)


def test_zero_shares_buy_returns_none(port):
    result = port.buy("AAPL", shares=0, price=100.0, timestamp=None, stop_loss=95.0, take_profit=110.0)
    assert result is None
