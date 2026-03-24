"""Portfolio state tracking."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .logger import get_logger

_log = get_logger(__name__)


@dataclass
class Position:
    """Represents an open position.

    Attributes:
        symbol: Ticker symbol.
        shares: Number of shares held.
        entry_price: Average entry price.
        stop_loss: Stop-loss price level.
        take_profit: Take-profit price level.
    """

    symbol: str
    shares: int
    entry_price: float
    stop_loss: float
    take_profit: float


@dataclass
class Trade:
    """Record of a completed trade.

    Attributes:
        symbol: Ticker symbol.
        action: ``"BUY"`` or ``"SELL"``.
        shares: Number of shares.
        price: Execution price.
        timestamp: Bar timestamp.
        pnl: Realised profit/loss (filled on close).
    """

    symbol: str
    action: str
    shares: int
    price: float
    timestamp: object
    pnl: float = 0.0


class Portfolio:
    """Track cash, open positions, and trade history.

    Args:
        initial_capital: Starting cash balance in USD.
    """

    def __init__(self, initial_capital: float) -> None:
        self.initial_capital = initial_capital
        self.cash: float = initial_capital
        self.positions: Dict[str, Position] = {}
        self.trades: List[Trade] = []

    # ------------------------------------------------------------------
    # Buy / Sell
    # ------------------------------------------------------------------

    def buy(
        self,
        symbol: str,
        shares: int,
        price: float,
        timestamp,
        stop_loss: float,
        take_profit: float,
        commission_pct: float = 0.001,
    ) -> Optional[Trade]:
        """Open or increase a long position.

        Args:
            symbol: Ticker symbol.
            shares: Number of shares to buy.
            price: Execution price per share.
            timestamp: Bar timestamp (for the trade record).
            stop_loss: Stop-loss price level.
            take_profit: Take-profit price level.
            commission_pct: One-way commission fraction.

        Returns:
            The :class:`Trade` record, or *None* if the order was rejected.
        """
        if shares <= 0:
            return None
        cost = shares * price * (1 + commission_pct)
        if cost > self.cash:
            _log.warning(
                "Insufficient funds to buy %d shares of %s @ %.2f (need %.2f, have %.2f)",
                shares, symbol, price, cost, self.cash,
            )
            return None

        self.cash -= cost
        if symbol in self.positions:
            pos = self.positions[symbol]
            total_shares = pos.shares + shares
            avg_price = (pos.shares * pos.entry_price + shares * price) / total_shares
            pos.shares = total_shares
            pos.entry_price = avg_price
            pos.stop_loss = stop_loss
            pos.take_profit = take_profit
        else:
            self.positions[symbol] = Position(
                symbol=symbol,
                shares=shares,
                entry_price=price,
                stop_loss=stop_loss,
                take_profit=take_profit,
            )

        trade = Trade(symbol=symbol, action="BUY", shares=shares, price=price, timestamp=timestamp)
        self.trades.append(trade)
        _log.info("BUY  %d x %s @ %.2f | cash left: %.2f", shares, symbol, price, self.cash)
        return trade

    def sell(
        self,
        symbol: str,
        shares: int,
        price: float,
        timestamp,
        commission_pct: float = 0.001,
    ) -> Optional[Trade]:
        """Close or reduce a long position.

        Args:
            symbol: Ticker symbol.
            shares: Number of shares to sell (clamped to position size).
            price: Execution price per share.
            timestamp: Bar timestamp.
            commission_pct: One-way commission fraction.

        Returns:
            The :class:`Trade` record, or *None* if no position exists.
        """
        if symbol not in self.positions:
            _log.warning("No position in %s to sell", symbol)
            return None

        pos = self.positions[symbol]
        shares = min(shares, pos.shares)
        proceeds = shares * price * (1 - commission_pct)
        pnl = shares * (price * (1 - commission_pct) - pos.entry_price * (1 + commission_pct))

        self.cash += proceeds
        pos.shares -= shares
        if pos.shares == 0:
            del self.positions[symbol]

        trade = Trade(symbol=symbol, action="SELL", shares=shares, price=price, timestamp=timestamp, pnl=pnl)
        self.trades.append(trade)
        _log.info(
            "SELL %d x %s @ %.2f | PnL: %.2f | cash: %.2f",
            shares, symbol, price, pnl, self.cash,
        )
        return trade

    # ------------------------------------------------------------------
    # Metrics
    # ------------------------------------------------------------------

    def market_value(self, prices: Dict[str, float]) -> float:
        """Return the total market value of all open positions.

        Args:
            prices: Mapping of symbol → current price.
        """
        return sum(pos.shares * prices.get(pos.symbol, pos.entry_price) for pos in self.positions.values())

    def total_value(self, prices: Dict[str, float]) -> float:
        """Return cash + market value of positions.

        Args:
            prices: Mapping of symbol → current price.
        """
        return self.cash + self.market_value(prices)

    def total_return(self, prices: Dict[str, float]) -> float:
        """Return the total return as a fraction (e.g. 0.15 = +15 %).

        Args:
            prices: Mapping of symbol → current price.
        """
        return (self.total_value(prices) / self.initial_capital) - 1

    def realised_pnl(self) -> float:
        """Sum of PnL from all completed (SELL) trades."""
        return sum(t.pnl for t in self.trades if t.action == "SELL")
