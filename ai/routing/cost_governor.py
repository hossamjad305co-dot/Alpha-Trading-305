"""Alpha Trading 305 - AI Adaptive Cost Governor.

Evaluates trade candidate expected value against token expenditure, enforcing that
AI-Adjusted Net Edge = Expected Edge - Trading Costs - AI Cost > 0.
"""

from typing import Any, Dict
from pydantic import BaseModel


class EscalationDecision(BaseModel):
    opportunity_id: str
    market_id: str
    symbol: str
    authorized_tier: str  # L0_QUANT | L1_FAST | L2_SPECIALISTS | L3_DEVILS_ADVOCATE | L4_COUNCIL
    expected_gross_edge_pct: float
    estimated_trading_friction_pct: float
    expected_ai_cost_usd: float
    ai_cost_drag_pct: float
    ai_adjusted_net_edge_pct: float
    escalation_approved: bool
    rejection_reason: str = ""


class AICostGovernor:
    """Master AI token cost governor preventing small-edge cannibalization."""

    @staticmethod
    def evaluate_escalation(
        opportunity_id: str,
        market_id: str,
        symbol: str,
        expected_gross_edge_pct: float,
        position_size_usd: float = 40.0,
        requested_tier: str = "L2_SPECIALISTS",
        ignore_zero_mode: bool = False,
    ) -> EscalationDecision:
        """Determine whether expected alpha justifies requested AI escalation tier."""
        from core.config.settings import get_settings
        settings = get_settings()

        # Zero-Cost Pure Quant Mode Lock
        if getattr(settings, "ZERO_TOKEN_QUANT_MODE", True) and not ignore_zero_mode:
            return EscalationDecision(
                opportunity_id=opportunity_id,
                market_id=market_id,
                symbol=symbol,
                authorized_tier="L0_QUANT",
                expected_gross_edge_pct=expected_gross_edge_pct,
                estimated_trading_friction_pct=0.04,
                expected_ai_cost_usd=0.0,
                ai_cost_drag_pct=0.0,
                ai_adjusted_net_edge_pct=round(expected_gross_edge_pct - 0.04, 4),
                escalation_approved=True,
                rejection_reason="ZERO_TOKEN_QUANT_MODE Active: 100% mathematical quant engine execution with $0.00 AI token spend.",
            )

        tier_costs = {
            "L0_QUANT": 0.0,
            "L1_FAST": 0.0005,
            "L2_SPECIALISTS": 0.005,
            "L3_DEVILS_ADVOCATE": 0.008,
            "L4_COUNCIL": 0.015,
        }
        ai_cost = tier_costs.get(requested_tier, 0.005)
        ai_drag_pct = (ai_cost / max(1.0, position_size_usd)) * 100.0
        trading_friction_pct = 0.04  # 4.0 bps base friction

        ai_adjusted_net = expected_gross_edge_pct - trading_friction_pct - ai_drag_pct

        # If net edge <= 0.20%, downgrade or reject expensive tier
        approved = ai_adjusted_net >= 0.20
        auth_tier = requested_tier if approved else ("L1_FAST" if ai_adjusted_net > 0 else "L0_QUANT")

        reason = "" if approved else f"Requested {requested_tier} cost (${ai_cost:.4f}) degrades net edge ({ai_adjusted_net:.3f}%). Downgraded to {auth_tier}."

        return EscalationDecision(
            opportunity_id=opportunity_id,
            market_id=market_id,
            symbol=symbol,
            authorized_tier=auth_tier,
            expected_gross_edge_pct=expected_gross_edge_pct,
            estimated_trading_friction_pct=trading_friction_pct,
            expected_ai_cost_usd=ai_cost,
            ai_cost_drag_pct=round(ai_drag_pct, 4),
            ai_adjusted_net_edge_pct=round(ai_adjusted_net, 4),
            escalation_approved=approved,
            rejection_reason=reason,
        )


_ai_cost_governor_instance = AICostGovernor()


def get_ai_cost_governor() -> AICostGovernor:
    """Singleton accessor for AICostGovernor."""
    global _ai_cost_governor_instance
    return _ai_cost_governor_instance
