"""Entry point for the Python Trading Bot."""

import argparse

from trading_bot import Config, DataFetcher, MovingAverageCrossover, RSIStrategy, Trader
from trading_bot.logger import get_logger

_log = get_logger("main")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Python Trading Bot – back-test runner")
    parser.add_argument("--symbol", default="AAPL", help="Ticker symbol to trade")
    parser.add_argument("--strategy", choices=["ma", "rsi"], default="ma", help="Strategy to use")
    parser.add_argument("--capital", type=float, default=10_000.0, help="Initial capital in USD")
    parser.add_argument("--period", default="2y", help="Historical data period (e.g. 1y, 2y, 6mo)")
    parser.add_argument("--start", default=None, help="Start date YYYY-MM-DD (overrides --period)")
    parser.add_argument("--end", default=None, help="End date YYYY-MM-DD")
    parser.add_argument("--short-window", type=int, default=20, help="Short SMA window (MA strategy)")
    parser.add_argument("--long-window", type=int, default=50, help="Long SMA window (MA strategy)")
    parser.add_argument("--rsi-period", type=int, default=14, help="RSI period")
    parser.add_argument("--rsi-oversold", type=float, default=30.0, help="RSI oversold threshold")
    parser.add_argument("--rsi-overbought", type=float, default=70.0, help="RSI overbought threshold")
    parser.add_argument("--stop-loss", type=float, default=0.02, help="Stop-loss fraction (e.g. 0.02)")
    parser.add_argument("--take-profit", type=float, default=0.05, help="Take-profit fraction (0 = disabled)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    config = Config(
        symbols=[args.symbol],
        initial_capital=args.capital,
        short_window=args.short_window,
        long_window=args.long_window,
        rsi_period=args.rsi_period,
        rsi_oversold=args.rsi_oversold,
        rsi_overbought=args.rsi_overbought,
        stop_loss_pct=args.stop_loss,
        take_profit_pct=args.take_profit,
    )

    if args.strategy == "ma":
        strategy = MovingAverageCrossover(
            short_window=config.short_window,
            long_window=config.long_window,
        )
    else:
        strategy = RSIStrategy(
            period=config.rsi_period,
            oversold=config.rsi_oversold,
            overbought=config.rsi_overbought,
        )

    fetcher = DataFetcher(config.data_interval)
    trader = Trader(config=config, strategy=strategy, data_fetcher=fetcher)

    _log.info("Running %s strategy back-test on %s", args.strategy.upper(), args.symbol)
    signals = trader.backtest(
        symbol=args.symbol,
        period=args.period,
        start=args.start,
        end=args.end,
    )

    final_value = signals["portfolio_value"].iloc[-1]
    total_return = (final_value / config.initial_capital - 1) * 100
    print(f"\n{'='*50}")
    print(f"Symbol        : {args.symbol}")
    print(f"Strategy      : {args.strategy.upper()}")
    print(f"Initial capital: ${config.initial_capital:,.2f}")
    print(f"Final value   : ${final_value:,.2f}")
    print(f"Total return  : {total_return:.2f}%")
    print(f"Realised PnL  : ${trader.portfolio.realised_pnl():,.2f}")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    main()
