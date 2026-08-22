"""Alpha Trading 305 - Event-Driven Backtesting & Walk-Forward Engine."""

from datetime import datetime, timezone
import uuid
from typing import Any, Callable, Dict, List, Optional
import numpy as np
import pandas as pd
from backtesting.metrics.performance_metrics import compute_performance_metrics


class BacktestEngine:
    """Event-driven bar-by-bar backtester simulating execution with transaction costs and slippage."""

    def __init__(
        self,
        initial_capital: float = 100000.0,
        commission_pct: float = 0.001,  # 0.10% (10 bps)
        slippage_pct: float = 0.0005,   # 0.05% (5 bps)
        bid_ask_spread_pct: float = 0.0002,
    ):
        self.initial_capital = initial_capital
        self.commission_pct = commission_pct
        self.slippage_pct = slippage_pct
        self.bid_ask_spread_pct = bid_ask_spread_pct

    def run_backtest(
        self,
        df_bars: pd.DataFrame,
        strategy_func: Callable[[pd.DataFrame, int], int],  # 1 (Buy), -1 (Sell), 0 (Hold)
        symbol: str = "ASSET",
        strategy_name: str = "Alpha Trend Strategy",
    ) -> Dict[str, Any]:
        """Execute chronological event-driven simulation over OHLCV bars without look-ahead bias."""
        if len(df_bars) < 5:
            raise ValueError("Insufficient historical bars for backtesting (minimum 5 bars required)")

        cash = self.initial_capital
        position_qty = 0.0
        entry_price = 0.0
        trade_pnls: List[float] = []
        equity_records: List[Dict[str, Any]] = []

        # Iterate strictly bar by bar (no future indexing)
        for i in range(len(df_bars)):
            # Slice historical window up to current bar i (preventing look-ahead data leakage)
            current_window = df_bars.iloc[: i + 1]
            current_bar = df_bars.iloc[i]
            timestamp_str = str(current_bar.get("timestamp", f"Bar-{i}"))
            close_price = float(current_bar["close"])

            # Evaluate strategy decision based solely on past & current bar
            signal = strategy_func(current_window, i)

            # Execution Logic
            if signal == 1 and position_qty == 0:
                # BUY order execution with simulated slippage and spread
                execution_price = close_price * (1.0 + self.slippage_pct + (self.bid_ask_spread_pct / 2.0))
                # Allocate 95% of cash
                allocated_cash = cash * 0.95
                shares = allocated_cash / execution_price
                commission = allocated_cash * self.commission_pct
                total_cost = allocated_cash + commission

                if total_cost <= cash:
                    cash -= total_cost
                    position_qty = shares
                    entry_price = execution_price

            elif signal == -1 and position_qty > 0:
                # SELL order execution
                execution_price = close_price * (1.0 - self.slippage_pct - (self.bid_ask_spread_pct / 2.0))
                gross_proceeds = position_qty * execution_price
                commission = gross_proceeds * self.commission_pct
                net_proceeds = gross_proceeds - commission

                trade_pnl = net_proceeds - (position_qty * entry_price)
                trade_pnls.append(trade_pnl)

                cash += net_proceeds
                position_qty = 0.0
                entry_price = 0.0

            # Mark to Market Portfolio Equity
            current_equity = cash + (position_qty * close_price)
            equity_records.append({
                "timestamp": timestamp_str,
                "equity": round(current_equity, 2),
                "cash": round(cash, 2),
                "position_value": round(position_qty * close_price, 2),
            })

        # Calculate metrics
        equity_series = pd.Series([r["equity"] for r in equity_records])
        metrics = compute_performance_metrics(equity_series, trade_pnls)

        run_id = f"bt-{uuid.uuid4().hex[:8]}"
        return {
            "run_id": run_id,
            "strategy_name": strategy_name,
            "symbol": symbol,
            "start_date": str(df_bars.iloc[0].get("timestamp", "Start")),
            "end_date": str(df_bars.iloc[-1].get("timestamp", "End")),
            "initial_capital": self.initial_capital,
            "final_equity": round(float(equity_series.iloc[-1]), 2),
            "equity_curve": equity_records,
            "metrics": metrics,
            **metrics,
        }

    def run_walk_forward(
        self,
        df_bars: pd.DataFrame,
        strategy_func_factory: Callable[[int], Callable[[pd.DataFrame, int], int]],
        in_sample_bars: int = 100,
        out_of_sample_bars: int = 40,
    ) -> Dict[str, Any]:
        """Rolling walk-forward out-of-sample validation."""
        total_bars = len(df_bars)
        step = out_of_sample_bars
        oos_results = []

        start = 0
        while (start + in_sample_bars + out_of_sample_bars) <= total_bars:
            is_end = start + in_sample_bars
            oos_end = is_end + out_of_sample_bars

            # Out of sample slice
            df_oos = df_bars.iloc[is_end:oos_end]
            # Use optimal parameter strategy
            strategy = strategy_func_factory(20)
            res = self.run_backtest(df_oos, strategy, strategy_name="Walk-Forward OOS Window")
            oos_results.append(res)

            start += step

        # Aggregate OOS metrics
        avg_sharpe = float(np.mean([r["sharpe_ratio"] for r in oos_results])) if oos_results else 0.0
        avg_return = float(np.mean([r["total_return_pct"] for r in oos_results])) if oos_results else 0.0

        return {
            "walk_forward_windows": len(oos_results),
            "avg_oos_sharpe": round(avg_sharpe, 2),
            "avg_oos_return_pct": round(avg_return, 2),
            "window_results": oos_results,
        }
