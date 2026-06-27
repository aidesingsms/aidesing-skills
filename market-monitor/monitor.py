#!/usr/bin/env python3
"""
Market Monitor — Real-time price analysis with trading signals.
Supports stocks (Yahoo Finance), crypto (Binance/ccxt), and TradingView webhooks.

Usage:
    python monitor.py                    # Run with config.json
    python monitor.py --config my.json  # Custom config file
    python monitor.py --symbol AAPL     # Quick single-symbol check
    python monitor.py --webhook          # Start TradingView webhook server only
"""
import argparse
import json
import logging
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import yfinance as yf
import pandas as pd
from colorama import Fore, Style, init as colorama_init

import indicators
import notifier

colorama_init(autoreset=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# symbol -> last alert timestamp
_last_alert: dict[str, datetime] = {}


def load_config(path: str) -> dict:
    config_path = Path(path)
    if not config_path.exists():
        logger.error("Config file not found: %s", path)
        logger.info("Copy config.example.json → config.json and fill in your tokens.")
        sys.exit(1)
    with open(config_path) as f:
        return json.load(f)


def fetch_stock_data(symbol: str, period: str = "1d", interval: str = "5m") -> pd.DataFrame | None:
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        if df.empty:
            logger.warning("No data for %s", symbol)
            return None
        return df
    except Exception as exc:
        logger.error("Failed to fetch %s: %s", symbol, exc)
        return None


def fetch_crypto_data(symbol: str, timeframe: str = "5m", limit: int = 100) -> pd.DataFrame | None:
    try:
        import ccxt
        exchange = ccxt.binance()
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(ohlcv, columns=["timestamp", "Open", "High", "Low", "Close", "Volume"])
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        df.set_index("timestamp", inplace=True)
        return df
    except Exception as exc:
        logger.error("Failed to fetch crypto %s: %s", symbol, exc)
        return None


def is_cooldown_active(symbol: str, cooldown_minutes: int) -> bool:
    if symbol not in _last_alert:
        return False
    elapsed = datetime.now() - _last_alert[symbol]
    return elapsed < timedelta(minutes=cooldown_minutes)


def print_status(symbol: str, price: float, signals: list[dict]) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    if not signals:
        print(f"{Fore.WHITE}[{ts}] {symbol:>10}  ${price:>12,.4f}  — sin señal")
        return

    buy = sum(1 for s in signals if s["action"] == "BUY")
    sell = sum(1 for s in signals if s["action"] == "SELL")
    dominant = "BUY" if buy >= sell else "SELL"
    color = Fore.GREEN if dominant == "BUY" else Fore.RED
    arrow = "▲" if dominant == "BUY" else "▼"

    print(f"{color}[{ts}] {symbol:>10}  ${price:>12,.4f}  {arrow} {dominant} "
          f"({len(signals)} señales: {buy}B/{sell}S)")
    for s in signals:
        icon = "  +" if s["action"] == "BUY" else "  -"
        print(f"{color}{icon} [{s['strategy']}] {s['reason']}")


def analyze_symbol(symbol: str, is_crypto: bool, config: dict) -> None:
    interval_cfg = config.get("intervals", {})
    timeframe = interval_cfg.get("candle_timeframe", "5m")

    if is_crypto:
        df = fetch_crypto_data(symbol, timeframe, interval_cfg.get("history_periods", 100))
    else:
        df = fetch_stock_data(symbol, period="5d", interval=timeframe)

    if df is None or len(df) < 30:
        return

    price = float(df["Close"].iloc[-1])
    signals = indicators.generate_signals(df, config)

    print_status(symbol, price, signals)

    if not signals:
        return

    alert_cfg = config.get("alerts", {})
    min_strength = alert_cfg.get("min_signal_strength", 2)
    cooldown = alert_cfg.get("cooldown_minutes", 30)

    if len(signals) >= min_strength and not is_cooldown_active(symbol, cooldown):
        _last_alert[symbol] = datetime.now()
        notifier.dispatch(config.get("notifications", {}), symbol, price, signals, timeframe)
        logger.info("Alert dispatched for %s", symbol)


def run_monitor(config: dict) -> None:
    watchlist = config.get("watchlist", {})
    stocks = watchlist.get("stocks", [])
    crypto = watchlist.get("crypto", [])
    forex = watchlist.get("forex", [])
    all_stocks = stocks + forex

    check_every = config.get("intervals", {}).get("check_every_seconds", 60)

    logger.info("Market Monitor started. Checking every %ds", check_every)
    logger.info("Stocks/Forex: %s", all_stocks)
    logger.info("Crypto: %s", crypto)
    print("-" * 60)

    while True:
        print(f"\n{Fore.CYAN}{'─'*60}")
        print(f"{Fore.CYAN}  Scan at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{Fore.CYAN}{'─'*60}")

        for symbol in all_stocks:
            analyze_symbol(symbol, is_crypto=False, config=config)

        for symbol in crypto:
            analyze_symbol(symbol, is_crypto=True, config=config)

        time.sleep(check_every)


def quick_check(symbol: str) -> None:
    """One-shot analysis for a single symbol, no config needed."""
    config = {
        "strategies": {
            "rsi": {"enabled": True, "period": 14, "oversold": 30, "overbought": 70},
            "macd": {"enabled": True, "fast": 12, "slow": 26, "signal": 9},
            "bollinger_bands": {"enabled": True, "period": 20, "std_dev": 2.0},
            "ema_cross": {"enabled": True, "fast_ema": 9, "slow_ema": 21},
            "volume_spike": {"enabled": True, "multiplier": 2.0},
        }
    }
    is_crypto = "/" in symbol
    if is_crypto:
        df = fetch_crypto_data(symbol)
    else:
        df = fetch_stock_data(symbol, period="5d", interval="5m")

    if df is None or len(df) < 30:
        print(f"No hay datos suficientes para {symbol}")
        return

    price = float(df["Close"].iloc[-1])
    signals = indicators.generate_signals(df, config)
    print_status(symbol, price, signals)

    if not signals:
        print(f"\n{symbol} — No hay señales activas en este momento.")
    else:
        buy = sum(1 for s in signals if s["action"] == "BUY")
        sell = sum(1 for s in signals if s["action"] == "SELL")
        print(f"\nResumen: {buy} señales de COMPRA, {sell} señales de VENTA")


def main() -> None:
    parser = argparse.ArgumentParser(description="Market Monitor Trading Alerts")
    parser.add_argument("--config", default="config.json", help="Path to config file")
    parser.add_argument("--symbol", help="Quick analysis for a single symbol (no config needed)")
    parser.add_argument("--webhook", action="store_true", help="Start TradingView webhook server")
    args = parser.parse_args()

    if args.symbol:
        quick_check(args.symbol)
        return

    config = load_config(args.config)

    if args.webhook:
        from webhook_server import start_webhook_server
        start_webhook_server(config)
        return

    tv_cfg = config.get("tradingview_webhook", {})
    if tv_cfg.get("enabled"):
        import threading
        from webhook_server import start_webhook_server
        t = threading.Thread(target=start_webhook_server, args=(config,), daemon=True)
        t.start()
        logger.info("TradingView webhook server started on port %s", tv_cfg.get("port", 5000))

    run_monitor(config)


if __name__ == "__main__":
    main()
