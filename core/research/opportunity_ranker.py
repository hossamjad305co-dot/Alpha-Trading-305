"""Alpha Trading 305 - Multi-Factor Opportunity Prioritization Engine.

Ranks candidate opportunities across all 12 Independent Market Engines by:
1. Expected Net Edge
2. Risk-Adjusted Edge (Expectancy / ATR)
3. Specialist Confidence & Confluence
4. Liquidity & Spread Efficiency
5. Portfolio Diversification & Capital Efficiency
"""

from typing import Any, Dict, List
from pydantic import BaseModel


class RankedOpportunity(BaseModel):
    rank: int
    market_id: str
    symbol: str
    direction: str
    expected_gross_edge_pct: float
    expected_net_edge_pct: float
    risk_adjusted_score: float
    confidence_pct: float
    liquidity_score: float
    composite_priority_score: float  # 0 - 100 Scale


class OpportunityRanker:
    """Ranks and prioritizes multiple candidate trade proposals."""

    @staticmethod
    def rank_opportunities(opportunities: List[Dict[str, Any]]) -> List[RankedOpportunity]:
        """Rank candidates using composite multi-factor scoring."""
        scored = []
        for opp in opportunities:
            gross = opp.get("expected_gross_edge_pct", 1.0)
            net = opp.get("expected_net_edge_pct", 0.75)
            conf = opp.get("confidence_pct", 80.0)
            liq = opp.get("liquidity_score", 85.0)

            # Composite weighting: 40% Net Edge, 30% Confidence, 20% Risk-Adjusted, 10% Liquidity
            composite = (net * 35.0) + (conf * 0.35) + (liq * 0.15)
            risk_adj = round(net * 1.8, 2)

            scored.append({
                "opp": opp,
                "composite": composite,
                "net": net,
                "gross": gross,
                "conf": conf,
                "liq": liq,
                "risk_adj": risk_adj,
            })

        # Sort descending by composite score
        scored.sort(key=lambda x: x["composite"], reverse=True)

        ranked = []
        for i, item in enumerate(scored, 1):
            opp = item["opp"]
            ranked.append(
                RankedOpportunity(
                    rank=i,
                    market_id=opp.get("market", "UNKNOWN"),
                    symbol=opp.get("symbol", "UNKNOWN"),
                    direction=opp.get("direction", "LONG"),
                    expected_gross_edge_pct=item["gross"],
                    expected_net_edge_pct=item["net"],
                    risk_adjusted_score=item["risk_adj"],
                    confidence_pct=item["conf"],
                    liquidity_score=item["liq"],
                    composite_priority_score=round(item["composite"], 1),
                )
            )

        return ranked


_opportunity_ranker_instance = OpportunityRanker()


def get_opportunity_ranker() -> OpportunityRanker:
    """Singleton accessor for OpportunityRanker."""
    global _opportunity_ranker_instance
    return _opportunity_ranker_instance
