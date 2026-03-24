"""Trading strategies that generate buy/sell signals."""

from abc import ABC, abstractmethod

import pandas as pd

from .indicators import Indicators


class BaseStrategy(ABC):
    """Abstract base class for all trading strategies.

    Subclasses must implement :meth:`generate_signals`.
    """

    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Compute trading signals for the given OHLCV data.

        Args:
            df: OHLCV DataFrame with at least a ``Close`` column.

        Returns:
            DataFrame with a ``signal`` column:
            ``1`` = buy, ``-1`` = sell, ``0`` = hold.
        """


class MovingAverageCrossover(BaseStrategy):
    """Dual Moving Average Crossover strategy.

    Generates a *buy* signal when the short SMA crosses above the long SMA
    and a *sell* signal when it crosses below.

    Args:
        short_window: Period for the short SMA.
        long_window: Period for the long SMA.
    """

    def __init__(self, short_window: int = 20, long_window: int = 50) -> None:
        if short_window >= long_window:
            raise ValueError("short_window must be less than long_window")
        self.short_window = short_window
        self.long_window = long_window

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate MA-crossover signals.

        Args:
            df: OHLCV DataFrame.

        Returns:
            Copy of *df* augmented with ``sma_short``, ``sma_long``, and
            ``signal`` columns.
        """
        result = df.copy()
        result["sma_short"] = Indicators.sma(df["Close"], self.short_window)
        result["sma_long"] = Indicators.sma(df["Close"], self.long_window)

        # 1 when short SMA is above long SMA, 0 otherwise
        result["position"] = (result["sma_short"] > result["sma_long"]).astype(int)

        # Signal fires only on the *change* (crossover event)
        result["signal"] = result["position"].diff().fillna(0).astype(int)
        return result


class RSIStrategy(BaseStrategy):
    """RSI mean-reversion strategy.

    Generates a *buy* signal when RSI drops below *oversold* and a *sell*
    signal when RSI rises above *overbought*.

    Args:
        period: RSI look-back period.
        oversold: RSI level treated as oversold (buy trigger).
        overbought: RSI level treated as overbought (sell trigger).
    """

    def __init__(
        self,
        period: int = 14,
        oversold: float = 30.0,
        overbought: float = 70.0,
    ) -> None:
        if not 0 <= oversold < overbought <= 100:
            raise ValueError("Must satisfy 0 ≤ oversold < overbought ≤ 100")
        self.period = period
        self.oversold = oversold
        self.overbought = overbought

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate RSI-based signals.

        Args:
            df: OHLCV DataFrame.

        Returns:
            Copy of *df* augmented with ``rsi`` and ``signal`` columns.
        """
        result = df.copy()
        result["rsi"] = Indicators.rsi(df["Close"], self.period)

        signal = pd.Series(0, index=df.index)
        signal[result["rsi"] < self.oversold] = 1
        signal[result["rsi"] > self.overbought] = -1
        result["signal"] = signal
        return result
