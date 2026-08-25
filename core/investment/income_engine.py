"""Alpha Trading 305 - Dividend & Cash Income Engine.

Performs fundamental distribution sustainability analysis, free cash flow coverage,
debt coverage screening, and algorithmic Yield Trap Detection.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SustainabilityGrade(str, Enum):
    PRISTINE = "PRISTINE"    # Score 90-100 (FCF payout < 50%, 15+ yr growth, AA debt)
    STRONG = "STRONG"        # Score 75-89 (FCF payout < 70%, 5+ yr growth, solid balance sheet)
    MODERATE = "MODERATE"    # Score 60-74 (FCF payout 70-85%, stable earnings)
    BORDERLINE = "BORDERLINE"# Score 45-59 (High leverage, cyclically compressed coverage)
    YIELD_TRAP = "YIELD_TRAP"# Score < 45 (Unsustainable payout, debt distress, dividend cut risk)


class IncomeAssetAnalysis(BaseModel):
    """Detailed income and dividend profile for an asset."""
    symbol: str
    asset_name: str
    asset_class: str
    dividend_yield_pct: float
    dividend_growth_5y_cagr_pct: float
    fcf_payout_ratio_pct: float
    earnings_payout_ratio_pct: float
    net_debt_to_ebitda: float
    consecutive_growth_years: int
    sustainability_score: float = Field(default=85.0, ge=0.0, le=100.0)
    sustainability_grade: SustainabilityGrade = SustainabilityGrade.STRONG
    is_yield_trap: bool = False
    yield_trap_warning_reasons: List[str] = Field(default_factory=list)
    ex_dividend_date: str = "2026-09-15"
    payment_date: str = "2026-09-30"


class IncomeEngine:
    """Dividend and Cash Income Analytics Engine."""

    def __init__(self):
        self.coverage_assets: Dict[str, IncomeAssetAnalysis] = {}
        self._init_default_income_assets()

    def _init_default_income_assets(self) -> None:
        defaults = [
            IncomeAssetAnalysis(
                symbol="JNJ",
                asset_name="Johnson & Johnson",
                asset_class="EQUITIES",
                dividend_yield_pct=3.1,
                dividend_growth_5y_cagr_pct=5.8,
                fcf_payout_ratio_pct=52.4,
                earnings_payout_ratio_pct=64.0,
                net_debt_to_ebitda=0.6,
                consecutive_growth_years=62,
                sustainability_score=94.0,
                sustainability_grade=SustainabilityGrade.PRISTINE,
                is_yield_trap=False,
                ex_dividend_date="2026-08-20",
                payment_date="2026-09-08",
            ),
            IncomeAssetAnalysis(
                symbol="O",
                asset_name="Realty Income Corp.",
                asset_class="REITS",
                dividend_yield_pct=5.6,
                dividend_growth_5y_cagr_pct=3.8,
                fcf_payout_ratio_pct=74.5,
                earnings_payout_ratio_pct=76.0,
                net_debt_to_ebitda=5.2,
                consecutive_growth_years=29,
                sustainability_score=82.5,
                sustainability_grade=SustainabilityGrade.STRONG,
                is_yield_trap=False,
                ex_dividend_date="2026-09-01",
                payment_date="2026-09-15",
            ),
            IncomeAssetAnalysis(
                symbol="CVX",
                asset_name="Chevron Corporation",
                asset_class="EQUITIES",
                dividend_yield_pct=4.2,
                dividend_growth_5y_cagr_pct=6.2,
                fcf_payout_ratio_pct=58.0,
                earnings_payout_ratio_pct=52.5,
                net_debt_to_ebitda=0.3,
                consecutive_growth_years=37,
                sustainability_score=88.0,
                sustainability_grade=SustainabilityGrade.STRONG,
                is_yield_trap=False,
                ex_dividend_date="2026-08-18",
                payment_date="2026-09-10",
            ),
            # Exemplary Yield Trap Candidate (Screened and Flagged)
            IncomeAssetAnalysis(
                symbol="TRAP_CORP",
                asset_name="Distressed High-Yield Legacy Corp",
                asset_class="EQUITIES",
                dividend_yield_pct=14.5,
                dividend_growth_5y_cagr_pct=-8.4,
                fcf_payout_ratio_pct=142.0,
                earnings_payout_ratio_pct=165.0,
                net_debt_to_ebitda=6.8,
                consecutive_growth_years=0,
                sustainability_score=28.0,
                sustainability_grade=SustainabilityGrade.YIELD_TRAP,
                is_yield_trap=True,
                yield_trap_warning_reasons=[
                    "FCF Payout Ratio (142%) exceeds 100% (Distribution funded by debt)",
                    "Net Debt / EBITDA of 6.8x indicates severe leverage distress",
                    "Negative 5-year dividend CAGR",
                ],
                ex_dividend_date="2026-09-10",
                payment_date="2026-09-25",
            ),
        ]

        for a in defaults:
            self.coverage_assets[a.symbol] = a

    def evaluate_income_profile(self, asset_data: Dict[str, Any]) -> IncomeAssetAnalysis:
        """Algorithmic distribution sustainability scoring and Yield Trap detection."""
        symbol = asset_data.get("symbol", "XYZ")
        name = asset_data.get("name", "Asset Name")
        asset_class = asset_data.get("asset_class", "EQUITIES")
        yield_pct = asset_data.get("dividend_yield_pct", 3.5)
        fcf_payout = asset_data.get("fcf_payout_ratio_pct", 55.0)
        debt_to_ebitda = asset_data.get("net_debt_to_ebitda", 1.2)
        growth_years = asset_data.get("consecutive_growth_years", 10)
        cagr_5y = asset_data.get("dividend_growth_5y_cagr_pct", 5.0)

        warnings = []
        is_trap = False

        # Yield Trap Flags
        if fcf_payout > 100.0:
            warnings.append(f"FCF payout ratio ({fcf_payout}%) > 100% (Cash deficit)")
            is_trap = True
        if debt_to_ebitda > 5.5 and asset_class != "REITS":
            warnings.append(f"Excessive corporate leverage (Net Debt/EBITDA: {debt_to_ebitda}x)")
            is_trap = True
        if yield_pct > 11.0 and fcf_payout > 85.0:
            warnings.append(f"Abnormally high optical yield ({yield_pct}%) unbacked by cash generation")
            is_trap = True

        # Sustainability Score Calculation (0-100)
        base_score = 100.0 - max(0.0, (fcf_payout - 50.0) * 0.8) - min(30.0, debt_to_ebitda * 4.0)
        if growth_years > 20:
            base_score += 10.0
        score = max(10.0, min(100.0, round(base_score, 1)))

        if score >= 90.0:
            grade = SustainabilityGrade.PRISTINE
        elif score >= 75.0:
            grade = SustainabilityGrade.STRONG
        elif score >= 60.0:
            grade = SustainabilityGrade.MODERATE
        elif score >= 45.0:
            grade = SustainabilityGrade.BORDERLINE
        else:
            grade = SustainabilityGrade.YIELD_TRAP
            is_trap = True

        return IncomeAssetAnalysis(
            symbol=symbol,
            asset_name=name,
            asset_class=asset_class,
            dividend_yield_pct=yield_pct,
            dividend_growth_5y_cagr_pct=cagr_5y,
            fcf_payout_ratio_pct=fcf_payout,
            earnings_payout_ratio_pct=asset_data.get("earnings_payout_ratio_pct", fcf_payout),
            net_debt_to_ebitda=debt_to_ebitda,
            consecutive_growth_years=growth_years,
            sustainability_score=score,
            sustainability_grade=grade,
            is_yield_trap=is_trap,
            yield_trap_warning_reasons=warnings,
            ex_dividend_date=asset_data.get("ex_dividend_date", "2026-09-15"),
            payment_date=asset_data.get("payment_date", "2026-09-30"),
        )

    def list_covered_assets(self) -> List[IncomeAssetAnalysis]:
        """List all covered dividend/income assets."""
        return list(self.coverage_assets.values())


_income_engine_instance: Optional[IncomeEngine] = None


def get_income_engine() -> IncomeEngine:
    """Singleton accessor for IncomeEngine."""
    global _income_engine_instance
    if _income_engine_instance is None:
        _income_engine_instance = IncomeEngine()
    return _income_engine_instance
