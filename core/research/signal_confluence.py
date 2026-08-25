"""Alpha Trading 305 - Signal Confluence & Evidence Independence Engine.

Combines signals across orthogonal dimensions (Technical, Macro, Sentiment,
Liquidity, Order Flow, On-Chain, Fundamentals) and strictly checks for evidence
independence to prevent circular reinforcement.
"""

from typing import Dict, List, Set
from pydantic import BaseModel, Field


class ConfluenceEvidence(BaseModel):
    source_type: str  # TECHNICAL | MACRO | SENTIMENT | LIQUIDITY | ORDER_FLOW | ON_CHAIN | FUNDAMENTAL
    source_name: str
    direction: str  # LONG | SHORT | NEUTRAL
    conviction_pct: float
    key_metric_value: str


class ConfluenceResult(BaseModel):
    symbol: str
    market_id: str
    total_evidence_sources_count: int
    independent_dimensions_count: int
    dimension_breakdown: List[str]
    is_confluence_valid: bool  # Requires >= 2 independent confirmation dimensions
    net_confluence_direction: str
    confluence_score: float  # 0 - 100 Scale
    redundancy_penalty_applied: bool


class SignalConfluenceEngine:
    """Evaluates multi-source evidence independence."""

    @staticmethod
    def evaluate_confluence(market_id: str, symbol: str, evidence_list: List[ConfluenceEvidence]) -> ConfluenceResult:
        """Evaluate evidence independence and eliminate circular confirmation."""
        distinct_dimensions: Set[str] = set()
        long_conviction = 0.0
        short_conviction = 0.0

        for item in evidence_list:
            distinct_dimensions.add(item.source_type)
            if item.direction == "LONG":
                long_conviction += item.conviction_pct
            elif item.direction == "SHORT":
                short_conviction += item.conviction_pct

        dim_count = len(distinct_dimensions)
        total_items = len(evidence_list)
        redundancy_penalty = total_items > dim_count * 2

        # Net direction
        if long_conviction > short_conviction and dim_count >= 2:
            net_dir = "LONG"
            score = min(98.0, (long_conviction / max(1, total_items)) * (1.0 if not redundancy_penalty else 0.85))
            valid = True
        elif short_conviction > long_conviction and dim_count >= 2:
            net_dir = "SHORT"
            score = min(98.0, (short_conviction / max(1, total_items)) * (1.0 if not redundancy_penalty else 0.85))
            valid = True
        else:
            net_dir = "NEUTRAL"
            score = 50.0
            valid = False

        return ConfluenceResult(
            symbol=symbol,
            market_id=market_id,
            total_evidence_sources_count=total_items,
            independent_dimensions_count=dim_count,
            dimension_breakdown=list(distinct_dimensions),
            is_confluence_valid=valid,
            net_confluence_direction=net_dir,
            confluence_score=round(score, 1),
            redundancy_penalty_applied=redundancy_penalty,
        )


_signal_confluence_engine_instance = SignalConfluenceEngine()


def get_signal_confluence_engine() -> SignalConfluenceEngine:
    """Singleton accessor for SignalConfluenceEngine."""
    global _signal_confluence_engine_instance
    return _signal_confluence_engine_instance
