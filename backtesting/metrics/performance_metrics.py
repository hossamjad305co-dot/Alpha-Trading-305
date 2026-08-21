"""Alpha Trading 305 - Backtesting Quantitative Performance Metrics."""

from typing import Any, Dict, List
import numpy as np
import pandas as pd


def compute_performance_metrics(
    equity_series: pd.Series,
    trade_pnls: List[float],
    risk_free_rate: float = 0.04,
) -> Dict[str, Any]:
    """Compute institutional quantitative return and risk metrics."""
    if len(equity_series) < 2:
        return {
            "total_return_pct": 0.0,
            "cagr_pct": 0.0,
            "annualized_volatility_pct": 0.0,
            "sharpe_ratio": 0.0,
            "sortino_ratio": 0.0,
            "calmar_ratio": 0.0,
            "max_drawdown_pct": 0.0,
            "win_rate_pct": 0.0,
            "profit_factor": 0.0,
            "total_trades": len(trade_pnls),
            "var_95_pct": 0.0,
            "cvar_95_pct": 0.0,
        }

    initial_equity = float(equity_series.iloc[0])
    final_equity = float(equity_series.iloc[-1])
    total_return = (final_equity - initial_equity) / initial_equity

    # Period daily returns
    daily_returns = equity_series.pct_change().dropna()
    num_days = max(1, len(daily_returns))
    years = num_days / 252.0

    # CAGR
    cagr = ((final_equity / initial_equity) ** (1.0 / max(0.01, years))) - 1.0 if years > 0 else total_return

    # Volatility
    vol = float(daily_returns.std() * np.sqrt(252)) if len(daily_returns) > 1 else 0.0

    # Sharpe Ratio
    excess_returns = daily_returns - (risk_free_rate / 252.0)
    sharpe = float(excess_returns.mean() / (daily_returns.std() + 1e-9) * np.sqrt(252)) if vol > 0 else 0.0

    # Sortino Ratio
    downside_returns = daily_returns[daily_returns < 0]
    downside_std = float(downside_returns.std() * np.sqrt(252)) if len(downside_returns) > 0 else 1e-6
    sortino = float(excess_returns.mean() / (downside_std + 1e-9) * np.sqrt(252)) if downside_std > 0 else 0.0

    # Max Drawdown
    cummax = equity_series.cummax()
    drawdowns = (equity_series - cummax) / cummax
    max_dd = float(abs(drawdowns.min()))

    # Calmar Ratio
    calmar = float(cagr / (max_dd + 1e-9)) if max_dd > 0 else 0.0

    # Trade statistics
    wins = [p for p in trade_pnls if p > 0]
    losses = [p for p in trade_pnls if p <= 0]
    win_rate = len(wins) / len(trade_pnls) if trade_pnls else 0.0
    gross_profits = sum(wins) if wins else 0.0
    gross_losses = abs(sum(losses)) if losses else 0.0
    profit_factor = float(gross_profits / (gross_losses + 1e-9)) if gross_losses > 0 else (10.0 if gross_profits > 0 else 1.0)

    # Value at Risk (Historical 95%)
    var_95 = float(abs(np.percentile(daily_returns, 5))) if len(daily_returns) >= 20 else 0.0
    cvar_returns = daily_returns[daily_returns <= -var_95]
    cvar_95 = float(abs(cvar_returns.mean())) if len(cvar_returns) > 0 else var_95

    return {
        "total_return_pct": round(total_return * 100, 2),
        "cagr_pct": round(cagr * 100, 2),
        "annualized_volatility_pct": round(vol * 100, 2),
        "sharpe_ratio": round(sharpe, 2),
        "sortino_ratio": round(sortino, 2),
        "calmar_ratio": round(calmar, 2),
        "max_drawdown_pct": round(max_dd * 100, 2),
        "win_rate_pct": round(win_rate * 100, 2),
        "profit_factor": round(profit_factor, 2),
        "total_trades": len(trade_pnls),
        "var_95_pct": round(var_95 * 100, 2),
        "cvar_95_pct": round(cvar_95 * 100, 2),
    }
