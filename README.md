# python-trading-bot

A modular, extensible algorithmic trading bot written in Python.  
It supports **back-testing** over historical data and **paper trading** tick-by-tick simulation with risk management built in.

---

## Features

| Feature | Details |
|---|---|
| **Strategies** | Moving-Average Crossover, RSI Mean-Reversion |
| **Indicators** | SMA, EMA, RSI, MACD, Bollinger Bands, ATR |
| **Risk management** | Position sizing, stop-loss, take-profit |
| **Portfolio tracking** | Cash, open positions, realised PnL, total return |
| **Data source** | Yahoo Finance via `yfinance` |
| **Back-testing** | Bar-by-bar historical simulation |
| **Paper trading** | Single-tick `trader.tick()` API |

---

## Project Structure

```
python-trading-bot/
├── trading_bot/
│   ├── __init__.py        # Public API
│   ├── config.py          # Configuration dataclass
│   ├── data_fetcher.py    # Yahoo Finance data download & cache
│   ├── indicators.py      # SMA, EMA, RSI, MACD, Bollinger Bands, ATR
│   ├── strategy.py        # MovingAverageCrossover & RSIStrategy
│   ├── risk_manager.py    # Position sizing, stop-loss, take-profit
│   ├── portfolio.py       # Cash, positions, trades, PnL
│   ├── trader.py          # Back-test engine & paper-trade tick
│   └── logger.py          # Centralised logging
├── tests/
│   ├── conftest.py
│   ├── test_config.py
│   ├── test_indicators.py
│   ├── test_strategy.py
│   ├── test_risk_manager.py
│   ├── test_portfolio.py
│   └── test_trader.py
├── main.py                # CLI entry point
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run a back-test from the command line

```bash
# Moving-Average Crossover on AAPL, 2 years of data
python main.py --symbol AAPL --strategy ma --period 2y

# RSI strategy on TSLA with custom thresholds
python main.py --symbol TSLA --strategy rsi --rsi-oversold 25 --rsi-overbought 75
```

Full options:

```
usage: main.py [-h] [--symbol SYMBOL] [--strategy {ma,rsi}]
               [--capital CAPITAL] [--period PERIOD]
               [--start START] [--end END]
               [--short-window SHORT_WINDOW] [--long-window LONG_WINDOW]
               [--rsi-period RSI_PERIOD]
               [--rsi-oversold RSI_OVERSOLD] [--rsi-overbought RSI_OVERBOUGHT]
               [--stop-loss STOP_LOSS] [--take-profit TAKE_PROFIT]
```

### 3. Use as a library

```python
from trading_bot import Config, DataFetcher, MovingAverageCrossover, Trader

config = Config(
    symbols=["MSFT"],
    initial_capital=10_000.0,
    short_window=20,
    long_window=50,
    stop_loss_pct=0.02,
    take_profit_pct=0.05,
)

strategy = MovingAverageCrossover(short_window=20, long_window=50)
trader = Trader(config=config, strategy=strategy)
signals = trader.backtest(symbol="MSFT", period="2y")
print(signals["portfolio_value"].iloc[-1])
```

---

## Running Tests

```bash
pip install pytest
pytest tests/ -v
```

---

## Configuration Reference

| Parameter | Default | Description |
|---|---|---|
| `symbols` | `["AAPL"]` | List of ticker symbols |
| `initial_capital` | `10000.0` | Starting cash (USD) |
| `max_position_pct` | `0.1` | Max fraction of capital per position |
| `stop_loss_pct` | `0.02` | Stop-loss distance below entry (2%) |
| `take_profit_pct` | `0.05` | Take-profit distance above entry (5%) |
| `short_window` | `20` | Short SMA period |
| `long_window` | `50` | Long SMA period |
| `rsi_period` | `14` | RSI look-back period |
| `rsi_overbought` | `70.0` | RSI overbought threshold |
| `rsi_oversold` | `30.0` | RSI oversold threshold |
| `data_interval` | `"1d"` | OHLCV bar interval |
| `commission_pct` | `0.001` | One-way commission fraction (0.1%) |

---

## Disclaimer

This software is provided for **educational purposes only**.  
It is **not** financial advice. Trading involves risk; past performance does not guarantee future results.

