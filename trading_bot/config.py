"""Configuration management for the trading bot."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Config:
    """Central configuration for the trading bot.

    Attributes:
        symbols: List of ticker symbols to trade.
        initial_capital: Starting capital in USD.
        max_position_pct: Maximum fraction of capital in a single position.
        stop_loss_pct: Stop-loss percentage below entry price (0.02 = 2%).
        take_profit_pct: Take-profit percentage above entry price (0.0 = disabled).
        short_window: Short moving-average period for MA-crossover strategy.
        long_window: Long moving-average period for MA-crossover strategy.
        rsi_period: Look-back period for RSI calculation.
        rsi_overbought: RSI level considered overbought (sell signal).
        rsi_oversold: RSI level considered oversold (buy signal).
        data_interval: OHLCV bar interval (e.g. "1d", "1h").
        commission_pct: Round-trip commission as a fraction (0.001 = 0.1%).
    """

    symbols: List[str] = field(default_factory=lambda: ["AAPL"])
    initial_capital: float = 10_000.0
    max_position_pct: float = 0.1
    stop_loss_pct: float = 0.02
    take_profit_pct: float = 0.05
    short_window: int = 20
    long_window: int = 50
    rsi_period: int = 14
    rsi_overbought: float = 70.0
    rsi_oversold: float = 30.0
    data_interval: str = "1d"
    commission_pct: float = 0.001

    def validate(self) -> None:
        """Raise *ValueError* if any parameter is out of range."""
        if not self.symbols:
            raise ValueError("symbols must not be empty")
        if self.initial_capital <= 0:
            raise ValueError("initial_capital must be positive")
        if not 0 < self.max_position_pct <= 1:
            raise ValueError("max_position_pct must be in (0, 1]")
        if not 0 <= self.stop_loss_pct < 1:
            raise ValueError("stop_loss_pct must be in [0, 1)")
        if not 0 <= self.take_profit_pct < 1:
            raise ValueError("take_profit_pct must be in [0, 1)")
        if self.short_window <= 0 or self.long_window <= 0:
            raise ValueError("window periods must be positive")
        if self.short_window >= self.long_window:
            raise ValueError("short_window must be less than long_window")
        if self.rsi_period <= 0:
            raise ValueError("rsi_period must be positive")
        if not 0 <= self.rsi_oversold < self.rsi_overbought <= 100:
            raise ValueError("RSI thresholds must satisfy 0 ≤ oversold < overbought ≤ 100")
        if self.commission_pct < 0:
            raise ValueError("commission_pct must be non-negative")
