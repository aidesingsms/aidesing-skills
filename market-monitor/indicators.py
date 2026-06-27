"""Technical indicators for market analysis."""
import pandas as pd
import numpy as np


def rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    delta = prices.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def macd(prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    ema_fast = prices.ewm(span=fast, adjust=False).mean()
    ema_slow = prices.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def bollinger_bands(prices: pd.Series, period: int = 20, std_dev: float = 2.0):
    sma = prices.rolling(window=period).mean()
    std = prices.rolling(window=period).std()
    upper = sma + (std * std_dev)
    lower = sma - (std * std_dev)
    return upper, sma, lower


def ema(prices: pd.Series, period: int) -> pd.Series:
    return prices.ewm(span=period, adjust=False).mean()


def volume_spike(volumes: pd.Series, period: int = 20, multiplier: float = 2.0) -> pd.Series:
    avg_volume = volumes.rolling(window=period).mean()
    return volumes > (avg_volume * multiplier)


def generate_signals(df: pd.DataFrame, config: dict) -> list[dict]:
    """Run all enabled strategies and return buy/sell signals."""
    signals = []
    close = df["Close"]
    strategies = config.get("strategies", {})

    rsi_cfg = strategies.get("rsi", {})
    if rsi_cfg.get("enabled"):
        rsi_vals = rsi(close, rsi_cfg.get("period", 14))
        current_rsi = rsi_vals.iloc[-1]
        prev_rsi = rsi_vals.iloc[-2]
        oversold = rsi_cfg.get("oversold", 30)
        overbought = rsi_cfg.get("overbought", 70)

        if prev_rsi < oversold and current_rsi >= oversold:
            signals.append({"strategy": "RSI", "action": "BUY",
                            "reason": f"RSI cruzó zona oversold ({current_rsi:.1f})"})
        elif prev_rsi > overbought and current_rsi <= overbought:
            signals.append({"strategy": "RSI", "action": "SELL",
                            "reason": f"RSI cruzó zona overbought ({current_rsi:.1f})"})

    macd_cfg = strategies.get("macd", {})
    if macd_cfg.get("enabled"):
        macd_line, signal_line, hist = macd(
            close,
            macd_cfg.get("fast", 12),
            macd_cfg.get("slow", 26),
            macd_cfg.get("signal", 9),
        )
        if hist.iloc[-2] < 0 and hist.iloc[-1] >= 0:
            signals.append({"strategy": "MACD", "action": "BUY",
                            "reason": "MACD histograma cruzó al alza"})
        elif hist.iloc[-2] > 0 and hist.iloc[-1] <= 0:
            signals.append({"strategy": "MACD", "action": "SELL",
                            "reason": "MACD histograma cruzó a la baja"})

    bb_cfg = strategies.get("bollinger_bands", {})
    if bb_cfg.get("enabled"):
        upper, middle, lower = bollinger_bands(
            close, bb_cfg.get("period", 20), bb_cfg.get("std_dev", 2.0)
        )
        price = close.iloc[-1]
        if price <= lower.iloc[-1]:
            signals.append({"strategy": "Bollinger", "action": "BUY",
                            "reason": f"Precio tocó banda inferior (${price:.2f})"})
        elif price >= upper.iloc[-1]:
            signals.append({"strategy": "Bollinger", "action": "SELL",
                            "reason": f"Precio tocó banda superior (${price:.2f})"})

    ema_cfg = strategies.get("ema_cross", {})
    if ema_cfg.get("enabled"):
        fast_ema = ema(close, ema_cfg.get("fast_ema", 9))
        slow_ema = ema(close, ema_cfg.get("slow_ema", 21))
        if fast_ema.iloc[-2] < slow_ema.iloc[-2] and fast_ema.iloc[-1] >= slow_ema.iloc[-1]:
            signals.append({"strategy": "EMA Cross", "action": "BUY",
                            "reason": "EMA rápida cruzó hacia arriba de EMA lenta"})
        elif fast_ema.iloc[-2] > slow_ema.iloc[-2] and fast_ema.iloc[-1] <= slow_ema.iloc[-1]:
            signals.append({"strategy": "EMA Cross", "action": "SELL",
                            "reason": "EMA rápida cruzó hacia abajo de EMA lenta"})

    vol_cfg = strategies.get("volume_spike", {})
    if vol_cfg.get("enabled") and "Volume" in df.columns:
        spikes = volume_spike(df["Volume"], multiplier=vol_cfg.get("multiplier", 2.0))
        if spikes.iloc[-1]:
            action = "BUY" if close.iloc[-1] > close.iloc[-2] else "SELL"
            signals.append({"strategy": "Volume Spike", "action": action,
                            "reason": f"Volumen {vol_cfg.get('multiplier', 2.0)}x sobre promedio"})

    return signals
