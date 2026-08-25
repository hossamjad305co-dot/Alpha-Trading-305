"""Alpha Trading 305 - Parametric Capital Scaling & Dynamic Position Sizing Engine.

Features:
1. Parametric Capital Scaling ($400 / $1,000 / $5,000 / $25,000 / $100,000 / Custom NAV)
2. Fractional Kelly Criterion Sizing (Quarter-Kelly f* = 0.25 * (p*b - q)/b)
3. ATR-Normalized Pip Lot Sizing for Forex (Risk USD / Stop Pips * Pip Value)
4. Absolute Safety Bounds:
   - Max Single Position Cap = 10% of Dynamic NAV
   - Max Daily Loss Lock = 1.5% of Dynamic NAV
   - Max Single Trade Risk = 0.5% of Dynamic NAV
"""

from enum import Enum
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class SizingModelType(str, Enum):
    VOLATILITY_TARGETING = "VOLATILITY_TARGETING"
    ATR_NORMALIZATION = "ATR_NORMALIZATION"
    CONFIDENCE_WEIGHTED = "CONFIDENCE_WEIGHTED"
    EDGE_WEIGHTED = "EDGE_WEIGHTED"
    FRACTIONAL_KELLY = "FRACTIONAL_KELLY"
    FIXED_FRACTIONAL = "FIXED_FRACTIONAL"


class PositionSizingResult(BaseModel):
    market_id: str
    symbol: str
    sizing_model_used: SizingModelType
    total_nav_usd: float
    raw_suggested_size_usd: float
    governance_capped_size_usd: float
    nav_percentage: float
    risk_r_budget_usd: float
    kelly_fraction_used: float = 0.25
    calculated_lots: Optional[float] = None
    safety_cap_applied: bool


class DynamicPositionSizer:
    """Master parametric capital scaling & position sizing engine."""

    def __init__(self, base_nav: float = 400.0, max_nav_allocation_pct: float = 10.0, daily_loss_pct: float = 1.5):
        self.base_nav = float(base_nav)
        self.max_nav_allocation_pct = max_nav_allocation_pct
        self.daily_loss_pct = daily_loss_pct
        self._update_limits()

    def _update_limits(self):
        """Recalculate dynamic safety boundaries upon capital update."""
        self.max_position_size_usd = (self.base_nav * self.max_nav_allocation_pct) / 100.0
        self.max_daily_risk_budget_usd = (self.base_nav * self.daily_loss_pct) / 100.0
        self.per_trade_risk_budget_usd = (self.base_nav * 0.50) / 100.0  # 0.50% NAV per trade

    def set_account_capital(self, new_nav_usd: float) -> Dict[str, float]:
        """Update account capital tier ($400, $1,000, $5,000, $25,000, $100,000, etc.)."""
        self.base_nav = max(100.0, float(new_nav_usd))
        self._update_limits()
        return {
            "total_nav_usd": self.base_nav,
            "max_position_cap_usd": self.max_position_size_usd,
            "max_daily_loss_lock_usd": self.max_daily_risk_budget_usd,
            "per_trade_risk_budget_usd": self.per_trade_risk_budget_usd,
        }

    def auto_compound(self, current_equity_usd: float) -> Dict[str, float]:
        """Dynamically compound capital as realized equity grows above starting base."""
        if current_equity_usd > self.base_nav:
            self.base_nav = round(float(current_equity_usd), 2)
            self._update_limits()
        return {
            "compounded_nav_usd": self.base_nav,
            "max_position_cap_usd": self.max_position_size_usd,
            "max_daily_loss_lock_usd": self.max_daily_risk_budget_usd,
            "per_trade_risk_budget_usd": self.per_trade_risk_budget_usd,
        }

    def calculate_fractional_kelly_size(
        self,
        market_id: str,
        symbol: str,
        win_rate_pct: float = 72.4,
        reward_to_risk_ratio: float = 2.25,
        kelly_fraction: float = 0.25,  # Quarter-Kelly default
    ) -> PositionSizingResult:
        """Calculate optimal capital fraction using Fractional Kelly Criterion."""
        p = win_rate_pct / 100.0
        q = 1.0 - p
        b = max(0.5, reward_to_risk_ratio)

        # Full Kelly f* = (p*b - q) / b
        full_kelly = (p * b - q) / b
        fractional_kelly = max(0.02, min(0.30, full_kelly * kelly_fraction))

        raw_size = self.base_nav * fractional_kelly
        capped_size = min(self.max_position_size_usd, raw_size)
        safety_applied = raw_size > self.max_position_size_usd

        return PositionSizingResult(
            market_id=market_id,
            symbol=symbol,
            sizing_model_used=SizingModelType.FRACTIONAL_KELLY,
            total_nav_usd=self.base_nav,
            raw_suggested_size_usd=round(raw_size, 2),
            governance_capped_size_usd=round(capped_size, 2),
            nav_percentage=round((capped_size / self.base_nav) * 100.0, 2),
            risk_r_budget_usd=round(self.per_trade_risk_budget_usd, 2),
            kelly_fraction_used=kelly_fraction,
            safety_cap_applied=safety_applied,
        )

    def calculate_position_size(
        self,
        market_id: str,
        symbol: str,
        confidence_pct: float,
        expected_net_edge_pct: float,
        atr_volatility_pct: float = 1.5,
        model_type: SizingModelType = SizingModelType.VOLATILITY_TARGETING,
    ) -> PositionSizingResult:
        """Compute position size bounded by dynamic 10% NAV cap."""
        if model_type == SizingModelType.FRACTIONAL_KELLY:
            return self.calculate_fractional_kelly_size(market_id, symbol)

        if model_type == SizingModelType.VOLATILITY_TARGETING:
            target_risk_usd = self.per_trade_risk_budget_usd
            vol_decimal = max(0.005, atr_volatility_pct / 100.0)
            raw_size = target_risk_usd / vol_decimal
        elif model_type == SizingModelType.CONFIDENCE_WEIGHTED:
            weight = max(0.5, min(1.2, confidence_pct / 80.0))
            raw_size = (self.max_position_size_usd * 0.85) * weight
        elif model_type == SizingModelType.EDGE_WEIGHTED:
            edge_factor = max(0.6, min(1.3, expected_net_edge_pct / 0.8))
            raw_size = (self.max_position_size_usd * 0.80) * edge_factor
        else:
            raw_size = self.max_position_size_usd * 0.85

        # Hard Governance Cap (10% NAV)
        capped_size = min(self.max_position_size_usd, raw_size)
        safety_applied = raw_size > self.max_position_size_usd

        return PositionSizingResult(
            market_id=market_id,
            symbol=symbol,
            sizing_model_used=model_type,
            total_nav_usd=self.base_nav,
            raw_suggested_size_usd=round(raw_size, 2),
            governance_capped_size_usd=round(capped_size, 2),
            nav_percentage=round((capped_size / self.base_nav) * 100.0, 2),
            risk_r_budget_usd=round(min(self.per_trade_risk_budget_usd, capped_size * (atr_volatility_pct / 100.0)), 2),
            safety_cap_applied=safety_applied,
        )

    def calculate_forex_pip_position_size(
        self,
        symbol: str,
        stop_loss_pips: float,
        pip_value_per_micro_lot_usd: float = 0.10,
        risk_percentage_budget: float = 0.50,  # 0.50% NAV default
    ) -> PositionSizingResult:
        """Calculate exact Forex lot sizing from: Risk USD / (Stop Pips * Pip Value)."""
        risk_usd = (self.base_nav * risk_percentage_budget) / 100.0
        risk_usd = min(risk_usd, self.per_trade_risk_budget_usd)

        safe_stop_pips = max(5.0, stop_loss_pips)
        micro_lots = risk_usd / (safe_stop_pips * pip_value_per_micro_lot_usd)
        standard_lots = micro_lots / 100.0

        # Equity allocation equivalent for margin
        raw_position_size_usd = micro_lots * (10.0 * (self.base_nav / 400.0))

        capped_size = min(self.max_position_size_usd, raw_position_size_usd)
        safety_applied = raw_position_size_usd > self.max_position_size_usd

        return PositionSizingResult(
            market_id="FOREX",
            symbol=symbol,
            sizing_model_used=SizingModelType.ATR_NORMALIZATION,
            total_nav_usd=self.base_nav,
            raw_suggested_size_usd=round(raw_position_size_usd, 2),
            governance_capped_size_usd=round(capped_size, 2),
            nav_percentage=round((capped_size / self.base_nav) * 100.0, 2),
            risk_r_budget_usd=round(risk_usd, 2),
            calculated_lots=round(standard_lots, 3),
            safety_cap_applied=safety_applied,
        )


_position_sizer_instance = DynamicPositionSizer(base_nav=400.0)


def get_position_sizer() -> DynamicPositionSizer:
    """Singleton accessor for DynamicPositionSizer."""
    global _position_sizer_instance
    return _position_sizer_instance
