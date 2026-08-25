"""Alpha Trading 305 - Dynamic Edge Threshold Calculator.

Calculates market-specific required gross edge hurdles accounting for:
Spread + Slippage + Market Impact + Latency Drag + Expected AI Cost + Minimum Net Alpha Target.
"""

from typing import Any, Dict
from pydantic import BaseModel


class DynamicEdgeRequirement(BaseModel):
    market_id: str
    symbol: str
    spread_friction_pct: float
    slippage_friction_pct: float
    ai_cost_friction_pct: float
    latency_drag_pct: float
    minimum_net_alpha_hurdle_pct: float
    total_required_gross_edge_pct: float
    admitted: bool
    rejection_reason: str = ""


class DynamicEdgeCalculator:
    """Calculates market-specific edge requirements."""

    def __init__(self):
        self.market_base_frictions: Dict[str, Dict[str, float]] = {
            "FOREX": {"spread_bps": 1.8, "slippage_bps": 0.8, "latency_ms": 15.0},
            "CRYPTO": {"spread_bps": 2.5, "slippage_bps": 3.5, "latency_ms": 25.0},
            "EQUITIES": {"spread_bps": 1.5, "slippage_bps": 1.0, "latency_ms": 20.0},
            "ETF": {"spread_bps": 0.8, "slippage_bps": 0.5, "latency_ms": 18.0},
            "COMMODITIES": {"spread_bps": 2.2, "slippage_bps": 1.8, "latency_ms": 22.0},
            "INDICES": {"spread_bps": 0.9, "slippage_bps": 0.6, "latency_ms": 16.0},
            "FUTURES": {"spread_bps": 1.0, "slippage_bps": 0.8, "latency_ms": 12.0},
            "OPTIONS": {"spread_bps": 4.5, "slippage_bps": 2.0, "latency_ms": 28.0},
            "BONDS": {"spread_bps": 0.8, "slippage_bps": 0.5, "latency_ms": 24.0},
            "REITS": {"spread_bps": 1.4, "slippage_bps": 0.8, "latency_ms": 22.0},
            "CARBON_MARKETS": {"spread_bps": 3.5, "slippage_bps": 2.0, "latency_ms": 30.0},
            "INTEREST_RATES": {"spread_bps": 0.5, "slippage_bps": 0.4, "latency_ms": 15.0},
        }

    def evaluate_opportunity_edge(
        self,
        market_id: str,
        symbol: str,
        expected_gross_edge_pct: float,
        ai_cost_usd: float = 0.005,
        position_size_usd: float = 40.0,
    ) -> DynamicEdgeRequirement:
        """Evaluate if gross expected edge sufficiently exceeds all friction and cost components."""
        frictions = self.market_base_frictions.get(market_id.upper().strip(), {"spread_bps": 2.0, "slippage_bps": 1.0, "latency_ms": 20.0})

        spread_pct = frictions["spread_bps"] / 100.0
        slippage_pct = frictions["slippage_bps"] / 100.0
        ai_pct = (ai_cost_usd / max(1.0, position_size_usd)) * 100.0
        latency_pct = 0.005
        min_net_hurdle_pct = 0.40  # Minimum 40 bps net edge required

        total_hurdle = spread_pct + slippage_pct + ai_pct + latency_pct + min_net_hurdle_pct
        admitted = expected_gross_edge_pct >= total_hurdle

        reason = "" if admitted else f"Gross edge ({expected_gross_edge_pct:.3f}%) fails to clear required friction hurdle ({total_hurdle:.3f}%)"

        return DynamicEdgeRequirement(
            market_id=market_id,
            symbol=symbol,
            spread_friction_pct=round(spread_pct, 4),
            slippage_friction_pct=round(slippage_pct, 4),
            ai_cost_friction_pct=round(ai_pct, 4),
            latency_drag_pct=round(latency_pct, 4),
            minimum_net_alpha_hurdle_pct=min_net_hurdle_pct,
            total_required_gross_edge_pct=round(total_hurdle, 4),
            admitted=admitted,
            rejection_reason=reason,
        )


_dynamic_edge_calculator_instance = DynamicEdgeCalculator()


def get_dynamic_edge_calculator() -> DynamicEdgeCalculator:
    """Singleton accessor for DynamicEdgeCalculator."""
    global _dynamic_edge_calculator_instance
    return _dynamic_edge_calculator_instance
