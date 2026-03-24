"""Main trading engine: back-test and paper-trade execution."""

from typing import Optional

import pandas as pd

from .config import Config
from .data_fetcher import DataFetcher
from .logger import get_logger
from .portfolio import Portfolio
from .risk_manager import RiskManager
from .strategy import BaseStrategy

_log = get_logger(__name__)


class Trader:
    """Orchestrates data fetching, signal generation, and order execution.

    Supports both *back-testing* (iterating over historical data) and a
    single-step *paper-trade* tick for live/simulation use.

    Args:
        config: Bot configuration.
        strategy: Signal-generation strategy to use.
        data_fetcher: Optional pre-configured :class:`DataFetcher` instance.
    """

    def __init__(
        self,
        config: Config,
        strategy: BaseStrategy,
        data_fetcher: Optional[DataFetcher] = None,
    ) -> None:
        config.validate()
        self.config = config
        self.strategy = strategy
        self.portfolio = Portfolio(config.initial_capital)
        self.risk_manager = RiskManager(config)
        self.data_fetcher = data_fetcher or DataFetcher(config.data_interval)

    # ------------------------------------------------------------------
    # Back-test
    # ------------------------------------------------------------------

    def backtest(
        self,
        symbol: str,
        period: str = "2y",
        start: Optional[str] = None,
        end: Optional[str] = None,
    ) -> pd.DataFrame:
        """Run a vectorised back-test over historical data.

        The engine iterates bar-by-bar over the signal DataFrame returned by
        the strategy, buying on ``signal == 1`` and selling on ``signal == -1``
        (or when a stop-loss / take-profit level is hit).

        Args:
            symbol: Ticker symbol.
            period: Look-back period (ignored if *start* is given).
            start: Start date ``"YYYY-MM-DD"``.
            end: End date ``"YYYY-MM-DD"``.

        Returns:
            The signal DataFrame augmented with ``portfolio_value`` at each bar.
        """
        _log.info("Starting backtest for %s", symbol)
        df = self.data_fetcher.fetch(symbol, period=period, start=start, end=end)
        signals = self.strategy.generate_signals(df)

        portfolio_values = []
        for ts, row in signals.iterrows():
            price = float(row["Close"])
            sig = int(row.get("signal", 0))

            # Check stop-loss / take-profit for any open position
            if symbol in self.portfolio.positions:
                pos = self.portfolio.positions[symbol]
                if self.risk_manager.should_stop_loss(pos.entry_price, price):
                    _log.info("Stop-loss triggered for %s @ %.2f", symbol, price)
                    self.portfolio.sell(
                        symbol, pos.shares, price, ts, self.config.commission_pct
                    )
                elif self.risk_manager.should_take_profit(pos.entry_price, price):
                    _log.info("Take-profit triggered for %s @ %.2f", symbol, price)
                    self.portfolio.sell(
                        symbol, pos.shares, price, ts, self.config.commission_pct
                    )
                elif sig == -1:
                    self.portfolio.sell(
                        symbol, pos.shares, price, ts, self.config.commission_pct
                    )
            elif sig == 1:
                shares = self.risk_manager.position_size(self.portfolio.cash, price)
                if shares > 0:
                    stop = self.risk_manager.stop_loss_price(price)
                    tp = self.risk_manager.take_profit_price(price)
                    self.portfolio.buy(
                        symbol, shares, price, ts, stop, tp, self.config.commission_pct
                    )

            portfolio_values.append(self.portfolio.total_value({symbol: price}))

        signals["portfolio_value"] = portfolio_values
        self._log_summary(symbol, signals)
        return signals

    # ------------------------------------------------------------------
    # Paper-trade tick
    # ------------------------------------------------------------------

    def tick(self, symbol: str, price: float, signal: int, timestamp=None) -> None:
        """Process a single price tick for paper trading.

        Args:
            symbol: Ticker symbol.
            price: Current market price.
            signal: Trading signal (``1`` buy, ``-1`` sell, ``0`` hold).
            timestamp: Optional timestamp for the trade record.
        """
        if symbol in self.portfolio.positions:
            pos = self.portfolio.positions[symbol]
            if self.risk_manager.should_stop_loss(pos.entry_price, price):
                _log.info("Stop-loss triggered for %s @ %.2f", symbol, price)
                self.portfolio.sell(symbol, pos.shares, price, timestamp, self.config.commission_pct)
            elif self.risk_manager.should_take_profit(pos.entry_price, price):
                _log.info("Take-profit triggered for %s @ %.2f", symbol, price)
                self.portfolio.sell(symbol, pos.shares, price, timestamp, self.config.commission_pct)
            elif signal == -1:
                self.portfolio.sell(symbol, pos.shares, price, timestamp, self.config.commission_pct)
        elif signal == 1:
            shares = self.risk_manager.position_size(self.portfolio.cash, price)
            if shares > 0:
                stop = self.risk_manager.stop_loss_price(price)
                tp = self.risk_manager.take_profit_price(price)
                self.portfolio.buy(symbol, shares, price, timestamp, stop, tp, self.config.commission_pct)

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------

    def _log_summary(self, symbol: str, signals: pd.DataFrame) -> None:
        """Log a brief performance summary after a backtest."""
        final_value = signals["portfolio_value"].iloc[-1]
        total_ret = (final_value / self.config.initial_capital - 1) * 100
        n_buys = sum(1 for t in self.portfolio.trades if t.action == "BUY")
        n_sells = sum(1 for t in self.portfolio.trades if t.action == "SELL")
        realised = self.portfolio.realised_pnl()

        _log.info(
            "Backtest complete | %s | initial=%.2f final=%.2f return=%.2f%% "
            "trades(B/S)=%d/%d realised_pnl=%.2f",
            symbol,
            self.config.initial_capital,
            final_value,
            total_ret,
            n_buys,
            n_sells,
            realised,
        )
