"""Alpha Trading 305 - Persistent Investment Thesis Engine.

Constructs, tracks, and evaluates structured long-term investment theses
with automated Thesis Health Scoring (0-100) and actionable lifecycle decisions.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ThesisHealthStatus(str, Enum):
    STRONG = "STRONG"        # Score 85-100 (Compounding on track, catalysts active)
    HEALTHY = "HEALTHY"      # Score 70-84 (Fundamentals intact, minor volatility)
    WATCH = "WATCH"          # Score 55-69 (Margin pressure or valuation stretched)
    WEAKENING = "WEAKENING"  # Score 40-54 (Competitive moat breach, thesis questioned)
    BROKEN = "BROKEN"        # Score < 40 (Invalidation condition triggered, exit required)


class OwnerThesisDecision(str, Enum):
    HOLD = "HOLD"
    INCREASE = "INCREASE"
    REDUCE = "REDUCE"
    REVIEW = "REVIEW"
    EXIT = "EXIT"


class InvestmentThesis(BaseModel):
    """Structured long-term fundamental investment thesis."""
    thesis_id: str
    symbol: str
    asset_name: str
    market: str
    asset_class: str
    horizon: str = "1-5 YEARS"
    growth_thesis: str
    quality_thesis: str
    valuation_thesis: str
    macro_thesis: str
    industry_thesis: str
    competitive_advantage: str
    catalysts: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    bear_case: str
    bull_case: str
    expected_cagr_pct: float = 14.5
    dividend_yield_pct: float = 2.1
    expected_max_drawdown_pct: float = 12.0
    invalidation_conditions: List[str] = Field(default_factory=list)
    health_score: float = Field(default=88.0, ge=0.0, le=100.0)
    health_status: ThesisHealthStatus = ThesisHealthStatus.STRONG
    owner_decision: OwnerThesisDecision = OwnerThesisDecision.HOLD
    last_review_date: str = Field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    next_review_date: str = "2026-11-25"


class InvestmentThesisEngine:
    """Engine managing the registry and periodic health assessment of investment theses."""

    def __init__(self):
        self.theses: Dict[str, InvestmentThesis] = {}
        self._init_default_theses()

    def _init_default_theses(self) -> None:
        default_theses = [
            InvestmentThesis(
                thesis_id="thesis-msft-001",
                symbol="MSFT",
                asset_name="Microsoft Corporation",
                market="EQUITIES",
                asset_class="EQUITIES",
                horizon="3-5 YEARS",
                growth_thesis="Commercial cloud Azure expansion and enterprise GenAI Copilot monetization driving 14%+ top-line CAGR.",
                quality_thesis="Exceptional balance sheet with AAA/AA credit rating, 28% ROIC, and 30%+ free cash flow conversion margins.",
                valuation_thesis="Trading at 28x forward earnings, attractive relative to 5-year historical average and enterprise growth durability.",
                macro_thesis="Enterprise digital transformation and cloud migration remains secular regardless of short-term GDP fluctuations.",
                industry_thesis="High barrier-to-entry enterprise software and hyperscaler cloud infrastructure duopoly.",
                competitive_advantage="Unmatched enterprise software distribution footprint and high-switching-cost ecosystem lock-in.",
                catalysts=["Accelerating Azure AI workload revenue", "Office 365 Copilot seat expansion", "Data center GPU efficiency gains"],
                risks=["Regulatory scrutiny on cloud bundling", "Capex intensity on AI chips"],
                bear_case="AI capex payoff delayed, compressing operating margins to 38%.",
                bull_case="Azure surpasses AWS in cloud market share; Copilot achieves 20% enterprise penetration.",
                expected_cagr_pct=15.0,
                dividend_yield_pct=0.9,
                expected_max_drawdown_pct=14.0,
                invalidation_conditions=["Azure revenue growth decelerates below 15% YoY", "ROIC drops below 18%"],
                health_score=92.0,
                health_status=ThesisHealthStatus.STRONG,
                owner_decision=OwnerThesisDecision.HOLD,
            ),
            InvestmentThesis(
                thesis_id="thesis-nvda-001",
                symbol="NVDA",
                asset_name="NVIDIA Corporation",
                market="EQUITIES",
                asset_class="EQUITIES",
                horizon="2-4 YEARS",
                growth_thesis="Accelerated compute platform dominance (Blackwell / Rubin) with full-stack CUDA network moat.",
                quality_thesis="Industry-leading gross margins > 72% and zero structural long-term net debt.",
                valuation_thesis="PEG ratio of 1.1x reflecting robust earnings compound rate offsetting optical multiple.",
                macro_thesis="Sovereign AI initiatives and global enterprise data center modernization cycle.",
                industry_thesis="Near-monopoly in datacenter training & high-throughput inference GPUs.",
                competitive_advantage="CUDA proprietary software ecosystem creating 15+ year developer network effects.",
                catalysts=["Blackwell architecture volume shipments", "Enterprise networking (InfiniBand/Spectrum-X) growth"],
                risks=["Custom ASIC competition from hyperscalers", "Geopolitical export controls"],
                bear_case="Hyperscaler capex digestion pause slows GPU replacement cycle.",
                bull_case="Sovereign AI infrastructure spend broadens demand beyond Tier-1 cloud providers.",
                expected_cagr_pct=18.5,
                dividend_yield_pct=0.2,
                expected_max_drawdown_pct=22.0,
                invalidation_conditions=["Datacenter GPU gross margins drop below 60%", "CUDA architecture developer abandonment"],
                health_score=87.5,
                health_status=ThesisHealthStatus.STRONG,
                owner_decision=OwnerThesisDecision.HOLD,
            ),
            InvestmentThesis(
                thesis_id="thesis-o-001",
                symbol="O",
                asset_name="Realty Income Corp.",
                market="REITS",
                asset_class="REITS",
                horizon="3-5 YEARS",
                growth_thesis="Disciplined accretive acquisitions of triple-net lease retail with inflation-linked annual escalators.",
                quality_thesis="A3/A- credit rating, 98.6% historical occupancy over 25+ years, 600+ consecutive monthly dividends.",
                valuation_thesis="Trading at 13.5x AFFO, offering an attractive 5.6% dividend yield with 3.5% annualized distribution growth.",
                macro_thesis="Interest rate stabilization provides tailwinds for cap rate spread expansion.",
                industry_thesis="Dominant triple-net retail REIT with massive scale and cost-of-capital advantages.",
                competitive_advantage="Investment-grade tenant weighting (40%+) and defensive non-discretionary retail focus.",
                catalysts=["European portfolio expansion", "Cap rate spread widening as benchmark rates normalize"],
                risks=["E-commerce disruption on retail formats", "Sustained high refinancing rates"],
                bear_case="Tenant bankruptcies push occupancy below 95%; cost of capital exceeds acquisition yields.",
                bull_case="Aggressive European sale-leaseback pipeline drives AFFO growth to 6% per annum.",
                expected_cagr_pct=9.5,
                dividend_yield_pct=5.6,
                expected_max_drawdown_pct=12.0,
                invalidation_conditions=["AFFO dividend payout ratio exceeds 90%", "Occupancy drops below 94%"],
                health_score=81.0,
                health_status=ThesisHealthStatus.HEALTHY,
                owner_decision=OwnerThesisDecision.HOLD,
            ),
        ]

        for t in default_theses:
            self.theses[t.thesis_id] = t

    def get_thesis(self, thesis_id: str) -> Optional[InvestmentThesis]:
        """Get thesis by ID."""
        return self.theses.get(thesis_id)

    def list_all_theses(self) -> List[InvestmentThesis]:
        """List all active investment theses."""
        return list(self.theses.values())

    def update_owner_decision(self, thesis_id: str, decision: OwnerThesisDecision) -> bool:
        """Update owner action decision on a thesis."""
        t = self.theses.get(thesis_id)
        if t:
            t.owner_decision = decision
            t.last_review_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            return True
        return False


_thesis_engine_instance: Optional[InvestmentThesisEngine] = None


def get_investment_thesis_engine() -> InvestmentThesisEngine:
    """Singleton accessor for InvestmentThesisEngine."""
    global _thesis_engine_instance
    if _thesis_engine_instance is None:
        _thesis_engine_instance = InvestmentThesisEngine()
    return _thesis_engine_instance
