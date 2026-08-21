"""Unit tests for quantitative technical indicators."""

import numpy as np
import pandas as pd
import pytest
from quant.indicators.technical import (
    calculate_all_indicators,
    compute_atr,
    compute_bollinger_bands,
    compute_ema,
    compute_macd,
    compute_rsi,
    compute_sma,
    compute_supertrend,
)


@pytest.fixture
def sample_ohlcv():
    np.random.seed(42)
    n = 100
    prices = 100.0 + np.cumsum(np.random.normal(0.1, 1.0, n))
    highs = prices + np.random.uniform(0.5, 2.0, n)
    lows = prices - np.random.uniform(0.5, 2.0, n)
    opens = (highs + lows) / 2.0
    volumes = np.random.uniform(10000, 50000, n)
    return pd.DataFrame({
        "open": opens,
        "high": highs,
        "low": lows,
        "close": prices,
        "volume": volumes,
    })


def test_sma_ema(sample_ohlcv):
    close = sample_ohlcv["close"]
    sma20 = compute_sma(close, 20)
    ema20 = compute_ema(close, 20)

    assert len(sma20) == len(close)
    assert len(ema20) == len(close)
    assert not sma20.isnull().any()
    assert not ema20.isnull().any()


def test_rsi(sample_ohlcv):
    close = sample_ohlcv["close"]
    rsi = compute_rsi(close, 14)
    assert len(rsi) == len(close)
    assert (rsi >= 0.0).all()
    assert (rsi <= 100.0).all()


def test_macd(sample_ohlcv):
    close = sample_ohlcv["close"]
    macd_dict = compute_macd(close)
    assert "macd" in macd_dict
    assert "signal" in macd_dict
    assert "hist" in macd_dict
    assert len(macd_dict["macd"]) == len(close)


def test_bollinger_bands(sample_ohlcv):
    close = sample_ohlcv["close"]
    bb = compute_bollinger_bands(close, period=20, num_std=2.0)
    assert (bb["upper"] >= bb["middle"]).all()
    assert (bb["middle"] >= bb["lower"]).all()


def test_supertrend(sample_ohlcv):
    st = compute_supertrend(sample_ohlcv["high"], sample_ohlcv["low"], sample_ohlcv["close"])
    assert "supertrend" in st
    assert "direction" in st
    assert len(st["supertrend"]) == len(sample_ohlcv)
    assert set(st["direction"].unique()).issubset({"BULLISH", "BEARISH"})


def test_calculate_all_indicators(sample_ohlcv):
    res = calculate_all_indicators(sample_ohlcv)
    assert "sma_20" in res
    assert "rsi_14" in res
    assert "macd_line" in res
    assert "bollinger_upper" in res
    assert "atr_14" in res
    assert "supertrend_direction" in res
