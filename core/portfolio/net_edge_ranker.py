"""Alpha Trading 305 - Net Opportunity Ranking & Central Portfolio Manager.

Calculates exact expected net edge after ALL realistic costs:
Expected Net Edge = Gross P&L - Spread - Commission - Slippage - Funding - Borrow - Market Charges - AI Cost - Infra Cost

Ranks all submitted opportunities across all 12 market engines and feeds
only the highest net-edge opportunities into the deterministic risk engine.
"""

from datetime import datetime, timezone
import math
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from core.ai.event_router import CandidateOpportunity, Tier0Assessment
from core.markets.calendar import MarketCalendarEngine


class NetOpportunityCalculator:
    """Calculates comprehensive net edge and ranks multi-engine trade candidates."""

    def __init__(self, allocated_infra_cost_per_trade: float = 0.0005):
        self.allocated_infra_cost = allocated_infra_cost_per_trade

    def calculate_candidate_net_edge(
        self,
        market_id: str,
        symbol: str,
        direction: str,
        entry_price: float,
        target_price: float,
        stop_price: float,
        position_size: float,
        spread_bps: float,
        commission_rate_bps: float,
        estimated_slippage_bps: float,
        ai_cost_usd: float,
        win_probability: float = 0.58,
        data_quality_score: float = 95.0,
        specialist_id: Optional[str] = None,
        critic_verdict: Optional[str] = None,
        disagreement_pct: float = 15.0,
    ) -> CandidateOpportunity:
        """Compute the full breakdown of gross vs net expected edge."""
        notional_value = entry_price * position_size

        # 1. Gross P&L Calculations
        if direction == "BUY":
            gross_win_pnl = max(0.0, (target_price - entry_price) * position_size)
            gross_loss_pnl = max(0.0, (entry_price - stop_price) * position_size)
        else:
            gross_win_pnl = max(0.0, (entry_price - target_price) * position_size)
            gross_loss_pnl = max(0.0, (stop_price - entry_price) * position_size)

        gross_expected_pnl = (gross_win_pnl * win_probability) - (gross_loss_pnl * (1.0 - win_probability))

        # 2. Cost Components
        spread_cost = notional_value * (spread_bps / 10000.0)
        commission = notional_value * (commission_rate_bps / 10000.0) * 2.0  # Round-trip
        slippage = notional_value * (estimated_slippage_bps / 10000.0) * 2.0  # Entry + Exit
        funding = notional_value * 0.0001 if market_id == "CRYPTO" else 0.0  # 8h perp funding
        borrow_cost = notional_value * 0.00005 if direction == "SELL" else 0.0
        regulatory_fees = notional_value * 0.000025  # SEC/FINRA/NFA pass-through

        total_friction_costs = (
            spread_cost
            + commission
            + slippage
            + funding
            + borrow_cost
            + regulatory_fees
            + ai_cost_usd
            + self.allocated_infra_cost
        )

        net_edge_usd = gross_expected_pnl - total_friction_costs

        reward_to_risk = (gross_win_pnl / gross_loss_pnl) if gross_loss_pnl > 0 else 1.0
        cost_to_risk_pct = (total_friction_costs / gross_loss_pnl * 100.0) if gross_loss_pnl > 0 else 0.0

        # Confidence and Disagreement
        confidence_score = min(99.0, win_probability * 100.0 + (5.0 if net_edge_usd > 0 else -20.0))
        disagreement_spread = disagreement_pct / 100.0

        candidate_id = f"opp_{market_id.lower()}_{symbol.replace('/', '').lower()}_{int(datetime.now(timezone.utc).timestamp())}"

        # Rejection Rule Checks
        rejection_reason = None
        is_approved = True

        if net_edge_usd <= 0.0:
            is_approved = False
            rejection_reason = f"Negative expected net edge (-${abs(net_edge_usd):.4f} USD after costs)."
        elif reward_to_risk < 1.3:
            is_approved = False
            rejection_reason = f"Reward-to-risk ratio ({reward_to_risk:.2f}) below minimum 1.3 threshold."
        elif cost_to_risk_pct > 25.0:
            is_approved = False
            rejection_reason = f"Friction costs consume {cost_to_risk_pct:.1f}% of risk budget (> 25% max allowed)."
        elif data_quality_score < 70.0:
            is_approved = False
            rejection_reason = f"Data quality score ({data_quality_score:.1f}) below threshold."

        return CandidateOpportunity(
            candidate_id=candidate_id,
            market_id=market_id,
            symbol=symbol,
            direction=direction,
            tier_reached=2 if ai_cost_usd > 0 else 0,
            gross_expected_pnl=round(gross_expected_pnl, 4),
            spread_cost_usd=round(spread_cost, 4),
            commission_usd=round(commission, 4),
            slippage_usd=round(slippage, 4),
            funding_usd=round(funding, 4),
            borrow_cost_usd=round(borrow_cost, 4),
            regulatory_fees_usd=round(regulatory_fees, 4),
            ai_token_cost_usd=round(ai_cost_usd, 4),
            allocated_infra_cost_usd=round(self.allocated_infra_cost, 4),
            net_edge_usd=round(net_edge_usd, 4),
            confidence_score=round(confidence_score, 1),
            disagreement_spread=round(disagreement_spread, 2),
            liquidity_score=85.0,
            correlation_score=0.15,
            reward_to_risk=round(reward_to_risk, 2),
            cost_to_risk_pct=round(cost_to_risk_pct, 1),
            data_quality_score=round(data_quality_score, 1),
            specialist_agent_id=specialist_id,
            critic_verdict=critic_verdict or "PASSED",
            rejection_reason=rejection_reason,
            is_approved=is_approved,
        )

    def rank_and_filter_candidates(
        self,
        candidates: List[CandidateOpportunity],
        max_total_portfolio_executions: int = 2,
    ) -> List[CandidateOpportunity]:
        """Filter out rejected candidates and rank approved opportunities by net edge and R:R."""
        # Enforce max 3 candidates per engine ceiling
        by_engine: Dict[str, List[CandidateOpportunity]] = {}
        for c in candidates:
            by_engine.setdefault(c.market_id, []).append(c)

        capped_pool: List[CandidateOpportunity] = []
        for mid, opps in by_engine.items():
            # Take top 3 max per engine
            capped_pool.extend(sorted(opps, key=lambda x: x.net_edge_usd, reverse=True)[:3])

        # Filter approved
        approved = [c for c in capped_pool if c.is_approved]

        # Rank by net edge descending, then by reward_to_risk descending
        ranked = sorted(approved, key=lambda x: (x.net_edge_usd, x.reward_to_risk), reverse=True)

        return ranked[:max_total_portfolio_executions]
