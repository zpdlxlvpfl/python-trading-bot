"""Technical indicators computed on OHLCV DataFrames."""

import pandas as pd
import numpy as np


class Indicators:
    """Collection of technical indicator calculations.

    All methods are *static* – they operate on :class:`pandas.Series` or
    :class:`pandas.DataFrame` objects and return a new :class:`pandas.Series`.
    """

    @staticmethod
    def sma(series: pd.Series, window: int) -> pd.Series:
        """Simple Moving Average.

        Args:
            series: Price series (typically ``Close``).
            window: Look-back period.

        Returns:
            SMA series with the same index as *series*.
        """
        return series.rolling(window=window, min_periods=window).mean()

    @staticmethod
    def ema(series: pd.Series, window: int) -> pd.Series:
        """Exponential Moving Average.

        Args:
            series: Price series.
            window: Span for the EMA calculation.

        Returns:
            EMA series.
        """
        return series.ewm(span=window, adjust=False).mean()

    @staticmethod
    def rsi(series: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index (Wilder smoothing).

        Args:
            series: Price series.
            period: Look-back period (default 14).

        Returns:
            RSI series in the range [0, 100].
        """
        delta = series.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()

        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        return rsi

    @staticmethod
    def macd(
        series: pd.Series,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
    ) -> pd.DataFrame:
        """Moving Average Convergence/Divergence.

        Args:
            series: Price series.
            fast: Fast EMA period.
            slow: Slow EMA period.
            signal: Signal EMA period.

        Returns:
            DataFrame with columns ``["macd", "signal", "histogram"]``.
        """
        ema_fast = series.ewm(span=fast, adjust=False).mean()
        ema_slow = series.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return pd.DataFrame(
            {"macd": macd_line, "signal": signal_line, "histogram": histogram},
            index=series.index,
        )

    @staticmethod
    def bollinger_bands(
        series: pd.Series, window: int = 20, num_std: float = 2.0
    ) -> pd.DataFrame:
        """Bollinger Bands.

        Args:
            series: Price series.
            window: Rolling window period.
            num_std: Number of standard deviations for the bands.

        Returns:
            DataFrame with columns ``["upper", "middle", "lower"]``.
        """
        middle = series.rolling(window=window, min_periods=window).mean()
        std = series.rolling(window=window, min_periods=window).std()
        upper = middle + num_std * std
        lower = middle - num_std * std
        return pd.DataFrame(
            {"upper": upper, "middle": middle, "lower": lower},
            index=series.index,
        )

    @staticmethod
    def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Average True Range.

        Args:
            df: OHLCV DataFrame with ``High``, ``Low``, and ``Close`` columns.
            period: Look-back period.

        Returns:
            ATR series.
        """
        high = df["High"]
        low = df["Low"]
        prev_close = df["Close"].shift(1)
        tr = pd.concat(
            [high - low, (high - prev_close).abs(), (low - prev_close).abs()],
            axis=1,
        ).max(axis=1)
        return tr.ewm(alpha=1 / period, adjust=False).mean()
