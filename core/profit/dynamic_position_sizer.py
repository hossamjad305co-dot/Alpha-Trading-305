"""Alpha Trading 305 - Dynamic Volatility-Adjusted Position Sizing Engine.

Calculates optimal position sizes tailored to account capital ($400.00 baseline),
stop distance, asset volatility (ATR), trade quality score, and drawdown governor multiplier.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field
from core.schemas.proposals import TradeProposal
from core.schemas.risk import PortfolioState

logger = logging.getLogger("alpha.profit.sizer")


class SizingResult(BaseModel):
    """Deterministic Position Sizing Calculation Result."""
    symbol: str
    proposed_quantity: float
    recommended_quantity: float
    recommended_notional_usd: float
    risk_budget_usd: float
    stop_distance_usd: float
    volatility_atr: float
    drawdown_multiplier: float
    quality_multiplier: float
    max_position_cap_usd: float
    is_clamped: bool = False
    clamping_reason: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class DynamicPositionSizer:
    """Calculates risk-budgeted, volatility-scaled position sizes."""

    _instance: Optional["DynamicPositionSizer"] = None

    def __init__(
        self,
        default_risk_per_trade_pct: float = 0.75,  # 0.75% of $400 = $3.00 risk budget
        max_single_position_pct: float = 10.0,     # Max 10% NAV = $40.00 on $400
    ):
        self.default_risk_per_trade_pct = default_risk_per_trade_pct
        self.max_single_position_pct = max_single_position_pct

    @classmethod
    def get_instance(cls) -> "DynamicPositionSizer":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def calculate_size(
        self,
        proposal: TradeProposal,
        portfolio: PortfolioState,
        trade_quality_score: float = 80.0,
        drawdown_multiplier: float = 1.0,
        atr_value: Optional[float] = None,
        market_price: Optional[float] = None,
    ) -> SizingResult:
        """Compute exact position quantity based on risk budget and volatility."""
        ref_price = market_price or proposal.limit_price or 100.0
        equity = portfolio.total_equity if portfolio.total_equity > 0 else 400.0

        # 1. Base Risk Budget in USD (e.g. 0.75% of $400 = $3.00)
        base_risk_usd = (self.default_risk_per_trade_pct / 100.0) * equity

        # 2. Quality Multiplier (High quality allows up to 1.25x risk budget; lower quality reduces to 0.7x)
        if trade_quality_score >= 88.0:
            quality_mult = 1.25
        elif trade_quality_score >= 75.0:
            quality_mult = 1.0
        elif trade_quality_score >= 68.0:
            quality_mult = 0.75
        else:
            quality_mult = 0.50

        # 3. Effective Risk Budget
        effective_risk_usd = base_risk_usd * quality_mult * drawdown_multiplier

        # 4. Stop Loss Distance Calculation
        if proposal.stop_loss_price:
            stop_dist = abs(ref_price - proposal.stop_loss_price)
        elif atr_value and atr_value > 0:
            stop_dist = atr_value * 1.5
        else:
            stop_dist = ref_price * 0.02  # Default 2% stop distance

        stop_dist = max(stop_dist, ref_price * 0.001)  # Minimum distance floor

        # 5. Raw Target Shares / Units
        raw_qty = effective_risk_usd / stop_dist
        raw_notional = raw_qty * ref_price

        # 6. Apply Hard Single Position Concentration Cap (e.g. 10% NAV = $40.00)
        max_notional_cap = equity * (self.max_single_position_pct / 100.0)
        is_clamped = False
        clamping_reason = None

        final_notional = raw_notional
        if final_notional > max_notional_cap:
            final_notional = max_notional_cap
            is_clamped = True
            clamping_reason = f"Clamped to single position concentration cap ({self.max_single_position_pct}% NAV = ${max_notional_cap:.2f})"

        final_qty = round(final_notional / ref_price, 4)

        return SizingResult(
            symbol=proposal.symbol,
            proposed_quantity=proposal.quantity,
            recommended_quantity=final_qty,
            recommended_notional_usd=round(final_notional, 2),
            risk_budget_usd=round(effective_risk_usd, 2),
            stop_distance_usd=round(stop_dist, 4),
            volatility_atr=round(atr_value or 0.0, 4),
            drawdown_multiplier=round(drawdown_multiplier, 2),
            quality_multiplier=round(quality_mult, 2),
            max_position_cap_usd=round(max_notional_cap, 2),
            is_clamped=is_clamped,
            clamping_reason=clamping_reason,
        )


def get_position_sizer() -> DynamicPositionSizer:
    return DynamicPositionSizer.get_instance()
