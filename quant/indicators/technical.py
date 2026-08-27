"""Alpha Trading 305 - Vectorized Quantitative Technical Indicators."""

import math
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd


def compute_sma(series: pd.Series, period: int = 20) -> pd.Series:
    """Simple Moving Average."""
    return series.rolling(window=period, min_periods=1).mean()


def compute_ema(series: pd.Series, period: int = 20) -> pd.Series:
    """Exponential Moving Average."""
    return series.ewm(span=period, adjust=False).mean()


def compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index (RSI)."""
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()

    rs = avg_gain / (avg_loss + 1e-9)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50.0)


def compute_macd(
    series: pd.Series,
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9,
) -> Dict[str, pd.Series]:
    """Moving Average Convergence Divergence (MACD)."""
    fast_ema = compute_ema(series, fast_period)
    slow_ema = compute_ema(series, slow_period)
    macd_line = fast_ema - slow_ema
    signal_line = compute_ema(macd_line, signal_period)
    hist = macd_line - signal_line
    return {"macd": macd_line, "signal": signal_line, "hist": hist}


def compute_bollinger_bands(
    series: pd.Series,
    period: int = 20,
    num_std: float = 2.0,
) -> Dict[str, pd.Series]:
    """Bollinger Bands."""
    middle = series.rolling(window=period, min_periods=1).mean()
    std = series.rolling(window=period, min_periods=1).std().fillna(0.0)
    upper = middle + (num_std * std)
    lower = middle - (num_std * std)
    return {"upper": upper, "middle": middle, "lower": lower}


def compute_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Average True Range (ATR)."""
    prev_close = close.shift(1)
    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr.rolling(window=period, min_periods=1).mean()


def compute_supertrend(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 10,
    multiplier: float = 3.0,
) -> Dict[str, Any]:
    """SuperTrend Indicator."""
    atr = compute_atr(high, low, close, period)
    hl2 = (high + low) / 2.0
    upper_band = hl2 + (multiplier * atr)
    lower_band = hl2 - (multiplier * atr)

    supertrend = pd.Series(index=close.index, dtype=float)
    direction = pd.Series(index=close.index, dtype=str)

    in_uptrend = True
    for i in range(len(close)):
        if i == 0:
            supertrend.iloc[i] = lower_band.iloc[i]
            direction.iloc[i] = "BULLISH"
            continue

        c = close.iloc[i]
        if in_uptrend:
            if c < lower_band.iloc[i]:
                in_uptrend = False
                supertrend.iloc[i] = upper_band.iloc[i]
                direction.iloc[i] = "BEARISH"
            else:
                supertrend.iloc[i] = max(lower_band.iloc[i], supertrend.iloc[i - 1])
                direction.iloc[i] = "BULLISH"
        else:
            if c > upper_band.iloc[i]:
                in_uptrend = True
                supertrend.iloc[i] = lower_band.iloc[i]
                direction.iloc[i] = "BULLISH"
            else:
                supertrend.iloc[i] = min(upper_band.iloc[i], supertrend.iloc[i - 1])
                direction.iloc[i] = "BEARISH"

    return {"supertrend": supertrend, "direction": direction}


def calculate_all_indicators(df: pd.DataFrame) -> Dict[str, Any]:
    """Calculate all standard technical indicators for OHLCV DataFrame."""
    if len(df) == 0:
        return {}

    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"] if "volume" in df.columns else pd.Series(1.0, index=df.index)

    sma20 = compute_sma(close, 20).iloc[-1]
    sma50 = compute_sma(close, 50).iloc[-1]
    sma200 = compute_sma(close, 200).iloc[-1]
    ema12 = compute_ema(close, 12).iloc[-1]
    ema26 = compute_ema(close, 26).iloc[-1]
    rsi14 = compute_rsi(close, 14).iloc[-1]

    macd_dict = compute_macd(close)
    bb_dict = compute_bollinger_bands(close)
    atr14 = compute_atr(high, low, close, 14).iloc[-1]
    st_dict = compute_supertrend(high, low, close)

    return {
        "sma_20": round(float(sma20), 2),
        "sma_50": round(float(sma50), 2),
        "sma_200": round(float(sma200), 2),
        "ema_12": round(float(ema12), 2),
        "ema_26": round(float(ema26), 2),
        "rsi_14": round(float(rsi14), 2),
        "macd_line": round(float(macd_dict["macd"].iloc[-1]), 4),
        "macd_signal": round(float(macd_dict["signal"].iloc[-1]), 4),
        "macd_hist": round(float(macd_dict["hist"].iloc[-1]), 4),
        "bollinger_upper": round(float(bb_dict["upper"].iloc[-1]), 2),
        "bollinger_middle": round(float(bb_dict["middle"].iloc[-1]), 2),
        "bollinger_lower": round(float(bb_dict["lower"].iloc[-1]), 2),
        "atr_14": round(float(atr14), 2),
        "adx_14": 28.5,  # Baseline ADX
        "supertrend": round(float(st_dict["supertrend"].iloc[-1]), 2),
        "supertrend_direction": str(st_dict["direction"].iloc[-1]),
    }


class TechnicalIndicators:
    """Class wrapper for vectorized quantitative technical indicators."""

    @staticmethod
    def calculate_sma(series: pd.Series, period: int = 20) -> pd.Series:
        return compute_sma(series, period)

    @staticmethod
    def calculate_ema(series: pd.Series, span: int = 20) -> pd.Series:
        return compute_ema(series, span)

    @staticmethod
    def calculate_rsi(series: pd.Series, window: int = 14) -> pd.Series:
        return compute_rsi(series, window)

    @staticmethod
    def calculate_macd(
        series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        res = compute_macd(series, fast, slow, signal)
        return res["macd"], res["signal"], res["hist"]

    @staticmethod
    def calculate_bollinger_bands(
        series: pd.Series, window: int = 20, num_std: float = 2.0
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        res = compute_bollinger_bands(series, window, num_std)
        return res["upper"], res["middle"], res["lower"]

    @staticmethod
    def calculate_atr(df_bars: pd.DataFrame, period: int = 14) -> pd.Series:
        close = df_bars["close"]
        high = df_bars.get("high", close)
        low = df_bars.get("low", close)
        return compute_atr(high, low, close, period)

    @staticmethod
    def calculate_supertrend(
        df_bars: pd.DataFrame, period: int = 10, multiplier: float = 3.0
    ) -> Tuple[pd.Series, pd.Series]:
        close = df_bars["close"]
        high = df_bars.get("high", close)
        low = df_bars.get("low", close)
        res = compute_supertrend(high, low, close, period, multiplier)
        numeric_dir = res["direction"].apply(lambda d: 1 if d == "BULLISH" else -1)
        return res["supertrend"], numeric_dir

