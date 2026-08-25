"""Alpha Trading 305 - Transaction Cost Engine & Strategy Performance Tracking.

Calculates:
Gross P&L - Fees - Spread - Slippage - AI Cost - Market Impact = Net P&L
Tracks strategy metrics and flags underperforming strategies.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("alpha.profit.costs")


class TradeCostBreakdownData(BaseModel):
    """Detailed transaction cost breakdown for a completed trade."""
    trade_id: str
    symbol: str
    asset_class: str
    strategy_id: str
    quantity: float
    entry_price: float
    exit_price: float
    gross_pnl_usd: float
    fees_usd: float
    spread_usd: float
    slippage_usd: float
    ai_cost_usd: float
    market_impact_usd: float
    total_friction_usd: float
    net_pnl_usd: float
    net_return_pct: float
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class StrategyPerformanceMetricData(BaseModel):
    """Aggregated statistical performance metric for a strategy or asset class."""
    strategy_id: str
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate_pct: float = 0.0
    profit_factor: float = 0.0
    average_win_usd: float = 0.0
    average_loss_usd: float = 0.0
    expectancy_usd: float = 0.0
    average_r: float = 0.0
    gross_pnl_usd: float = 0.0
    net_pnl_usd: float = 0.0
    total_fees_usd: float = 0.0
    total_slippage_usd: float = 0.0
    total_ai_cost_usd: float = 0.0
    total_turnover_usd: float = 0.0
    max_drawdown_pct: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    status: str = "PERFORMING"  # PERFORMING | UNDERPERFORMING | PROBATION
    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class StrategyPerformanceTracker:
    """In-memory and persistent tracker of strategy statistical expectancy."""

    def __init__(self):
        self.performance_records: Dict[str, StrategyPerformanceMetricData] = {}
        self.trade_cost_history: List[TradeCostBreakdownData] = []

    def record_completed_trade(self, trade_cost: TradeCostBreakdownData) -> None:
        """Update strategy expectancy and cost aggregates upon trade completion."""
        self.trade_cost_history.append(trade_cost)
        sid = trade_cost.strategy_id
        if sid not in self.performance_records:
            self.performance_records[sid] = StrategyPerformanceMetricData(strategy_id=sid)

        p = self.performance_records[sid]
        p.total_trades += 1
        p.gross_pnl_usd += trade_cost.gross_pnl_usd
        p.net_pnl_usd += trade_cost.net_pnl_usd
        p.total_fees_usd += trade_cost.fees_usd
        p.total_slippage_usd += trade_cost.slippage_usd
        p.total_ai_cost_usd += trade_cost.ai_cost_usd
        notional = trade_cost.quantity * trade_cost.entry_price
        p.total_turnover_usd += notional

        if trade_cost.net_pnl_usd > 0:
            p.winning_trades += 1
        elif trade_cost.net_pnl_usd < 0:
            p.losing_trades += 1

        # Recompute Statistical Ratios
        p.win_rate_pct = round((p.winning_trades / p.total_trades * 100.0), 2)
        total_wins = sum(t.net_pnl_usd for t in self.trade_cost_history if t.strategy_id == sid and t.net_pnl_usd > 0)
        total_losses = abs(sum(t.net_pnl_usd for t in self.trade_cost_history if t.strategy_id == sid and t.net_pnl_usd < 0))

        p.profit_factor = round((total_wins / max(total_losses, 0.01)), 2)
        p.average_win_usd = round((total_wins / max(p.winning_trades, 1)), 2)
        p.average_loss_usd = round((total_losses / max(p.losing_trades, 1)), 2)

        # Mathematical Expectancy = (Win% * AvgWin) - (Loss% * AvgLoss)
        win_prob = p.winning_trades / p.total_trades
        loss_prob = p.losing_trades / p.total_trades
        p.expectancy_usd = round((win_prob * p.average_win_usd) - (loss_prob * p.average_loss_usd), 2)

        # Strategy Status Classification
        if p.total_trades >= 5 and p.expectancy_usd < 0:
            p.status = "UNDERPERFORMING"
            logger.warning(f"⚠️ Strategy {sid} marked UNDERPERFORMING (Expectancy: -${abs(p.expectancy_usd):.2f})")
        else:
            p.status = "PERFORMING"

        p.last_updated = datetime.now(timezone.utc).isoformat()


class TransactionCostEngine:
    """Calculates deterministic transaction friction and net profitability."""

    _instance: Optional["TransactionCostEngine"] = None

    def __init__(self):
        self.tracker = StrategyPerformanceTracker()

    @classmethod
    def get_instance(cls) -> "TransactionCostEngine":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def compute_trade_cost(
        self,
        trade_id: str,
        symbol: str,
        asset_class: str,
        strategy_id: str,
        quantity: float,
        entry_price: float,
        exit_price: float,
        side: str = "BUY",
        ai_cost_usd: float = 0.02,
    ) -> TradeCostBreakdownData:
        """Compute full friction breakdown and exact Net PnL."""
        notional = quantity * entry_price
        asset_cls = asset_class.upper()

        # Gross PnL
        if side.upper() in ["BUY", "LONG"]:
            gross_pnl = (exit_price - entry_price) * quantity
        else:
            gross_pnl = (entry_price - exit_price) * quantity

        # Fee rates by asset class
        if "CRYPTO" in asset_cls:
            fee_rate = 0.0008     # 8 bps
            spread_rate = 0.0006  # 6 bps
            slippage_rate = 0.0005# 5 bps
        elif "FX" in asset_cls or "FOREX" in asset_cls:
            fee_rate = 0.0002     # 2 bps
            spread_rate = 0.0004  # 4 bps
            slippage_rate = 0.0003# 3 bps
        else:  # Equities / ETFs
            fee_rate = 0.0003     # 3 bps
            spread_rate = 0.0003  # 3 bps
            slippage_rate = 0.0004# 4 bps

        fees_usd = round(notional * fee_rate, 4)
        spread_usd = round(notional * spread_rate, 4)
        slippage_usd = round(notional * slippage_rate, 4)
        market_impact_usd = round(notional * 0.0001, 4)

        total_friction = fees_usd + spread_usd + slippage_usd + ai_cost_usd + market_impact_usd
        net_pnl = round(gross_pnl - total_friction, 2)
        net_ret_pct = round((net_pnl / max(notional, 1.0)) * 100.0, 2)

        breakdown = TradeCostBreakdownData(
            trade_id=trade_id,
            symbol=symbol,
            asset_class=asset_class,
            strategy_id=strategy_id,
            quantity=quantity,
            entry_price=entry_price,
            exit_price=exit_price,
            gross_pnl_usd=round(gross_pnl, 2),
            fees_usd=fees_usd,
            spread_usd=spread_usd,
            slippage_usd=slippage_usd,
            ai_cost_usd=round(ai_cost_usd, 4),
            market_impact_usd=market_impact_usd,
            total_friction_usd=round(total_friction, 4),
            net_pnl_usd=net_pnl,
            net_return_pct=net_ret_pct,
        )

        self.tracker.record_completed_trade(breakdown)
        return breakdown


def get_cost_engine() -> TransactionCostEngine:
    return TransactionCostEngine.get_instance()
