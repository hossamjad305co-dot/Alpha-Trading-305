"""Unit tests for Backtesting engine and performance metrics."""

import numpy as np
import pandas as pd
import pytest
from backtesting.engine.backtest_engine import BacktestEngine
from backtesting.metrics.performance_metrics import compute_performance_metrics


def test_performance_metrics():
    # 100 days of ascending equity
    dates = pd.date_range("2026-01-01", periods=100)
    equity_values = 100000.0 * (1.0 + np.linspace(0, 0.15, 100))
    equity_series = pd.Series(equity_values, index=dates)
    pnls = [500.0, 300.0, -100.0, 450.0, -50.0]

    metrics = compute_performance_metrics(equity_series, pnls)
    assert metrics["total_return_pct"] == 15.0
    assert metrics["sharpe_ratio"] > 0
    assert metrics["win_rate_pct"] == 60.0
    assert metrics["profit_factor"] > 1.0


def test_backtest_execution():
    dates = pd.date_range("2026-01-01", periods=100)
    prices = 100.0 + np.cumsum(np.random.normal(0.05, 0.5, 100))
    df = pd.DataFrame({
        "timestamp": [d.isoformat() for d in dates],
        "open": prices,
        "high": prices + 0.5,
        "low": prices - 0.5,
        "close": prices,
        "volume": 10000,
    })

    # Strategy: Buy on bar 10, Sell on bar 50
    def simple_strategy(w, i):
        if i == 10:
            return 1
        elif i == 50:
            return -1
        return 0

    engine = BacktestEngine(initial_capital=100000.0)
    res = engine.run_backtest(df, simple_strategy, symbol="TEST")

    assert res["run_id"].startswith("bt-")
    assert "sharpe_ratio" in res
    assert "max_drawdown_pct" in res
    assert len(res["equity_curve"]) == 100
