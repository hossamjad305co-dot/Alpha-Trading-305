"""Alpha Trading 305 - Deterministic Expected Net Edge & Trade Quality Evaluator.

Evaluates:
Expected Net Edge = Gross Edge - Fees - Spread - Slippage - Execution Cost - AI Cost - Adverse Selection
Trade Quality Score (0 - 100) = Multi-factor weighted composite scoring.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field
from core.schemas.proposals import TradeProposal

logger = logging.getLogger("alpha.profit.edge")


class TradeQualityResult(BaseModel):
    """Deterministic Trade Quality Score and Net Edge Breakdown."""
    symbol: str
    trade_quality_score: float = Field(default=85.0, description="Composite score from 0 to 100")
    expected_gross_edge_pct: float = Field(default=1.20, description="Expected gross profit margin %")
    expected_net_edge_pct: float = Field(default=0.82, description="Expected net profit margin % after all friction")
    expected_risk_reward: float = Field(default=2.40, description="Target expected R:R ratio")
    estimated_total_cost_pct: float = Field(default=0.18, description="Aggregate transaction friction %")
    estimated_fee_pct: float = Field(default=0.04, description="Exchange / Broker commission %")
    estimated_spread_pct: float = Field(default=0.06, description="Bid-ask spread cost %")
    estimated_slippage_pct: float = Field(default=0.05, description="Expected execution slippage %")
    estimated_ai_cost_pct: float = Field(default=0.01, description="Estimated AI inference cost amortized %")
    estimated_adverse_selection_pct: float = Field(default=0.02, description="Estimated post-fill adverse selection %")
    is_eligible: bool = Field(default=True, description="Whether the opportunity meets minimum edge hurdles")
    rejection_reasons: list[str] = Field(default_factory=list)
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class EdgeEvaluator:
    """Calculates deterministic Expected Net Edge and Trade Quality Score (0 - 100)."""

    _instance: Optional["EdgeEvaluator"] = None

    def __init__(self, min_net_edge_pct: float = 0.20, min_quality_score: float = 65.0):
        self.min_net_edge_pct = min_net_edge_pct
        self.min_quality_score = min_quality_score

    @classmethod
    def get_instance(cls) -> "EdgeEvaluator":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def evaluate_opportunity(
        self,
        proposal: TradeProposal,
        market_data: Optional[Dict[str, Any]] = None,
        market_regime: str = "SIDEWAYS_LOW_VOL",
        historical_strategy_win_rate: float = 0.55,
    ) -> TradeQualityResult:
        """Evaluate expected net edge and calculate Trade Quality Score."""
        market_data = market_data or {}
        ref_price = proposal.limit_price or 100.0
        asset_cls = (proposal.asset_class or "EQUITIES").upper()

        # 1. Calculate Expected Gross Edge %
        if proposal.take_profit_price and proposal.stop_loss_price:
            gross_gain_pct = abs(proposal.take_profit_price - ref_price) / ref_price * 100.0
            stop_loss_pct = abs(ref_price - proposal.stop_loss_price) / ref_price * 100.0
            rr_ratio = gross_gain_pct / max(stop_loss_pct, 0.0001)
            gross_edge_pct = (gross_gain_pct * proposal.confidence) - (stop_loss_pct * (1.0 - proposal.confidence))
        else:
            rr_ratio = 2.0
            gross_edge_pct = 1.0 * proposal.confidence

        # 2. Estimate Transaction Cost Friction %
        if "CRYPTO" in asset_cls:
            fee_pct = 0.08
            spread_pct = 0.08
            slippage_pct = 0.06
        elif "FX" in asset_cls or "FOREX" in asset_cls:
            fee_pct = 0.02
            spread_pct = 0.04
            slippage_pct = 0.03
        else:  # Equities / ETFs
            fee_pct = 0.03
            spread_pct = 0.04
            slippage_pct = 0.04

        ai_cost_pct = 0.01
        adverse_selection_pct = 0.02
        total_friction_pct = fee_pct + spread_pct + slippage_pct + ai_cost_pct + adverse_selection_pct

        # 3. Expected Net Edge Formula:
        # Net Edge = Gross Edge - Fees - Spread - Slippage - Execution Cost - AI Cost - Adverse Selection
        expected_net_edge_pct = gross_edge_pct - total_friction_pct

        # 4. Compute 0 - 100 Trade Quality Score
        score = 0.0
        # Factor 1: AI Confidence (Max 20 pts)
        conf = proposal.confidence if proposal.confidence <= 1.0 else (proposal.confidence / 100.0)
        score += min(20.0, conf * 20.0)

        # Factor 2: Expected R:R (Max 20 pts)
        score += min(20.0, max(0.0, (rr_ratio / 3.0) * 20.0))

        # Factor 3: Expected Net Edge (Max 25 pts)
        score += min(25.0, max(0.0, (expected_net_edge_pct / 1.5) * 25.0))

        # Factor 4: Historical Strategy Expectancy (Max 15 pts)
        score += min(15.0, max(0.0, historical_strategy_win_rate * 25.0))

        # Factor 5: Regime Alignment & Volatility Suitability (Max 10 pts)
        is_trending = "TREND" in market_regime.upper() or "BULL" in market_regime.upper() or "BEAR" in market_regime.upper()
        score += 10.0 if is_trending else 7.0

        # Factor 6: Friction Ratio (Max 10 pts)
        friction_ratio = total_friction_pct / max(gross_edge_pct, 0.01)
        friction_pts = max(0.0, 10.0 - (friction_ratio * 10.0))
        score += min(10.0, friction_pts)

        final_score = round(min(100.0, max(0.0, score)), 1)
        reasons = []

        # Eligibility Checks
        if expected_net_edge_pct < self.min_net_edge_pct:
            reasons.append(f"Insufficient Expected Net Edge: {expected_net_edge_pct:.2f}% < required {self.min_net_edge_pct:.2f}%.")
        if final_score < self.min_quality_score:
            reasons.append(f"Trade Quality Score {final_score}/100 < required {self.min_quality_score}.")

        is_eligible = len(reasons) == 0

        return TradeQualityResult(
            symbol=proposal.symbol,
            trade_quality_score=final_score,
            expected_gross_edge_pct=round(gross_edge_pct, 2),
            expected_net_edge_pct=round(expected_net_edge_pct, 2),
            expected_risk_reward=round(rr_ratio, 2),
            estimated_total_cost_pct=round(total_friction_pct, 2),
            estimated_fee_pct=fee_pct,
            estimated_spread_pct=spread_pct,
            estimated_slippage_pct=slippage_pct,
            estimated_ai_cost_pct=ai_cost_pct,
            estimated_adverse_selection_pct=adverse_selection_pct,
            is_eligible=is_eligible,
            rejection_reasons=reasons,
        )


def get_edge_evaluator() -> EdgeEvaluator:
    return EdgeEvaluator.get_instance()
