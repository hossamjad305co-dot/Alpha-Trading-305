"""Unit tests for Walk-Forward Validation and Monte Carlo Stress Testing."""

import numpy as np
import pandas as pd
import pytest
from backtesting.validation.monte_carlo import MonteCarloEngine
from backtesting.validation.walk_forward import WalkForwardOptimizer


@pytest.fixture
def sample_bars():
    """Generate 100 historical bars for walk-forward validation."""
    dates = pd.date_range("2026-06-01", periods=100, freq="1h")
    trend = np.linspace(100, 140, 100)
    noise = np.random.normal(0, 1.0, 100)
    close = trend + noise
    df = pd.DataFrame({
        "timestamp": dates.astype(str),
        "open": close - 0.5,
        "high": close + 1.0,
        "low": close - 1.0,
        "close": close,
        "volume": np.random.uniform(500, 2000, 100),
    })
    return df


def simple_trend_strategy(df_window: pd.DataFrame, current_idx: int) -> int:
    """Simple strategy: Buy if close > SMA(10), else Sell."""
    if len(df_window) < 10:
        return 0
    close = df_window["close"]
    sma = float(close.tail(10).mean())
    curr = float(close.iloc[-1])
    return 1 if curr > sma else -1


def test_walk_forward_optimizer(sample_bars):
    """Verify Walk-Forward validation executes rolling in-sample / out-of-sample folds."""
    wfo = WalkForwardOptimizer(n_splits=3, in_sample_ratio=0.70)
    res = wfo.run_walk_forward(sample_bars, simple_trend_strategy, symbol="TEST_ASSET")

    assert res["symbol"] == "TEST_ASSET"
    assert res["total_folds"] >= 2
    assert "walk_forward_efficiency_ratio" in res
    assert "is_robust" in res
    assert len(res["folds"]) >= 2
    assert "is_return_pct" in res["folds"][0]
    assert "oos_return_pct" in res["folds"][0]


def test_monte_carlo_resampling():
    """Verify Monte Carlo simulation computes 95th/99th drawdown percentiles and ruin probability."""
    mc = MonteCarloEngine(iterations=200, initial_capital=100000.0)
    # Trade sequence: mix of +3%, -1.5%, +4%, -2%, +2.5%
    trade_pnls_pct = [3.0, -1.5, 4.0, -2.0, 2.5, -1.0, 3.5, -2.5, 1.5, 2.0]

    res = mc.run_simulation(trade_pnls_pct, simulation_trades_count=30)

    assert res["iterations"] == 200
    assert res["simulated_trades_per_run"] == 30
    assert res["confidence_95_max_drawdown_pct"] > 0.0
    assert res["confidence_99_max_drawdown_pct"] >= res["confidence_95_max_drawdown_pct"]
    assert res["expected_terminal_equity"] > 0.0
    assert 0.0 <= res["ruin_probability_pct"] <= 100.0
