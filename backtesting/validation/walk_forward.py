"""Alpha Trading 305 - Walk-Forward In-Sample & Out-of-Sample Validation Engine.

Divides historical time-series data into rolling training (in-sample) and testing (out-of-sample)
windows to verify strategy parameter robustness and eliminate overfitting / curve-fitting bias.
"""

from typing import Any, Callable, Dict, List, Tuple
import numpy as np
import pandas as pd
from backtesting.engine.backtest_engine import BacktestEngine


class WalkForwardOptimizer:
    """Walk-Forward rolling window validator."""

    def __init__(
        self,
        n_splits: int = 4,
        in_sample_ratio: float = 0.70,
        initial_capital: float = 100000.0,
    ):
        self.n_splits = n_splits
        self.in_sample_ratio = in_sample_ratio
        self.engine = BacktestEngine(initial_capital=initial_capital)

    def run_walk_forward(
        self,
        df_bars: pd.DataFrame,
        strategy_func: Callable[[pd.DataFrame, int], int],
        symbol: str = "ASSET",
        strategy_name: str = "Quantitative Strategy",
    ) -> Dict[str, Any]:
        """Execute multi-window Walk-Forward Out-Of-Sample validation."""
        total_len = len(df_bars)
        if total_len < 60:
            raise ValueError("Insufficient data points for Walk-Forward validation (minimum 60 required)")

        fold_size = total_len // self.n_splits
        fold_results: List[Dict[str, Any]] = []

        is_returns: List[float] = []
        oos_returns: List[float] = []

        for fold in range(self.n_splits):
            start_idx = fold * (total_len - fold_size) // max(self.n_splits - 1, 1) if self.n_splits > 1 else 0
            end_idx = min(start_idx + fold_size, total_len)
            fold_data = df_bars.iloc[start_idx:end_idx]

            split_point = int(len(fold_data) * self.in_sample_ratio)
            is_data = fold_data.iloc[:split_point]
            oos_data = fold_data.iloc[split_point:]

            if len(is_data) < 20 or len(oos_data) < 10:
                continue

            # Run In-Sample
            is_res = self.engine.run_backtest(is_data, strategy_func, symbol=symbol, strategy_name=strategy_name)
            # Run Out-of-Sample
            oos_res = self.engine.run_backtest(oos_data, strategy_func, symbol=symbol, strategy_name=strategy_name)

            is_ret = is_res.get("total_return_pct", is_res.get("metrics", {}).get("total_return_pct", 0.0))
            oos_ret = oos_res.get("total_return_pct", oos_res.get("metrics", {}).get("total_return_pct", 0.0))
            is_returns.append(is_ret)
            oos_returns.append(oos_ret)

            fold_results.append({
                "fold": fold + 1,
                "is_bars": len(is_data),
                "oos_bars": len(oos_data),
                "is_return_pct": is_ret,
                "is_sharpe": is_res.get("sharpe_ratio", is_res.get("metrics", {}).get("sharpe_ratio", 0.0)),
                "oos_return_pct": oos_ret,
                "oos_sharpe": oos_res.get("sharpe_ratio", oos_res.get("metrics", {}).get("sharpe_ratio", 0.0)),
                "oos_max_drawdown_pct": oos_res.get("max_drawdown_pct", oos_res.get("metrics", {}).get("max_drawdown_pct", 0.0)),
            })

        avg_is_ret = float(np.mean(is_returns)) if is_returns else 0.0
        avg_oos_ret = float(np.mean(oos_returns)) if oos_returns else 0.0

        # Walk-Forward Efficiency (WFE) = Avg OOS Return / Avg IS Return
        wfe_ratio = round(avg_oos_ret / max(abs(avg_is_ret), 1e-4), 4) if avg_is_ret != 0.0 else 1.0

        return {
            "strategy_name": strategy_name,
            "symbol": symbol,
            "total_folds": len(fold_results),
            "walk_forward_efficiency_ratio": wfe_ratio,
            "is_robust": bool(wfe_ratio >= 0.50),  # WFE >= 50% indicates robust OOS generalization
            "avg_in_sample_return_pct": round(avg_is_ret, 2),
            "avg_out_of_sample_return_pct": round(avg_oos_ret, 2),
            "folds": fold_results,
        }
