"""Alpha Trading 305 - Authoritative Dual Paper-Trading Profiles & Risk Governors.

Enforces strict separation between:
1. CAPITAL_REALISTIC_400: The ONLY profile evaluating readiness for $400 live account.
2. INFRASTRUCTURE_STRESS_TEST: High-throughput orchestration & queue testing only.
3. LIVE_400_LOCKED: Hard-locked future profile requiring manual operator confirmation.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field


class PaperProfileType(str, Enum):
    CAPITAL_REALISTIC_400 = "CAPITAL_REALISTIC_400"
    INFRASTRUCTURE_STRESS_TEST = "INFRASTRUCTURE_STRESS_TEST"
    LIVE_400_LOCKED = "LIVE_400_LOCKED"


class PaperProfileConfig(BaseModel):
    profile_type: PaperProfileType
    display_name: str
    description: str
    initial_capital_usd: float
    current_balance_usd: float
    current_equity_usd: float
    max_simultaneous_positions: int
    max_new_positions_per_day: int
    max_risk_per_trade_pct: float
    max_risk_per_trade_usd: float
    max_total_open_risk_pct: float
    max_total_open_risk_usd: float
    max_correlated_risk_pct: float
    daily_loss_stop_pct: float
    daily_loss_stop_usd: float
    weekly_loss_stop_pct: float
    weekly_loss_stop_usd: float
    max_drawdown_halt_pct: float
    max_drawdown_halt_usd: float
    allow_martingale: bool = False
    allow_averaging_down: bool = False
    allow_unbounded_grid: bool = False
    is_live_enabled: bool = False
    is_active: bool = True
    ineligible_markets: List[str] = Field(default_factory=list)


class PaperProfileManager:
    """Manages isolated ledgers and invariant governors for the paper profiles."""

    def __init__(self):
        self.profiles: Dict[PaperProfileType, PaperProfileConfig] = {
            PaperProfileType.CAPITAL_REALISTIC_400: PaperProfileConfig(
                profile_type=PaperProfileType.CAPITAL_REALISTIC_400,
                display_name="Capital-Realistic $400 Paper Portfolio",
                description="Authoritative validation profile for $400 capital readiness with ultra-conservative risk bounds.",
                initial_capital_usd=400.0,
                current_balance_usd=400.0,
                current_equity_usd=400.0,
                max_simultaneous_positions=2,
                max_new_positions_per_day=4,
                max_risk_per_trade_pct=0.25,  # 0.25% = $1.00
                max_risk_per_trade_usd=1.00,
                max_total_open_risk_pct=0.50,  # 0.50% = $2.00
                max_total_open_risk_usd=2.00,
                max_correlated_risk_pct=0.25,
                daily_loss_stop_pct=1.0,  # 1% = $4.00
                daily_loss_stop_usd=4.00,
                weekly_loss_stop_pct=3.0,  # 3% = $12.00
                weekly_loss_stop_usd=12.00,
                max_drawdown_halt_pct=8.0,  # 8% = $32.00
                max_drawdown_halt_usd=32.00,
                allow_martingale=False,
                allow_averaging_down=False,
                allow_unbounded_grid=False,
                is_live_enabled=False,
                is_active=True,
                ineligible_markets=["FUTURES", "BONDS", "CARBON_MARKETS"],  # High margin contract markets
            ),
            PaperProfileType.INFRASTRUCTURE_STRESS_TEST: PaperProfileConfig(
                profile_type=PaperProfileType.INFRASTRUCTURE_STRESS_TEST,
                display_name="Infrastructure Stress-Test Environment",
                description="High-volume simulation for server, queues, database concurrency, and UI stress testing.",
                initial_capital_usd=10000.0,
                current_balance_usd=10000.0,
                current_equity_usd=10000.0,
                max_simultaneous_positions=8,
                max_new_positions_per_day=24,
                max_risk_per_trade_pct=1.0,
                max_risk_per_trade_usd=100.0,
                max_total_open_risk_pct=5.0,
                max_total_open_risk_usd=500.0,
                max_correlated_risk_pct=2.0,
                daily_loss_stop_pct=3.0,
                daily_loss_stop_usd=300.0,
                weekly_loss_stop_pct=6.0,
                weekly_loss_stop_usd=600.0,
                max_drawdown_halt_pct=15.0,
                max_drawdown_halt_usd=1500.0,
                allow_martingale=False,
                allow_averaging_down=False,
                allow_unbounded_grid=False,
                is_live_enabled=False,
                is_active=True,
                ineligible_markets=[],
            ),
            PaperProfileType.LIVE_400_LOCKED: PaperProfileConfig(
                profile_type=PaperProfileType.LIVE_400_LOCKED,
                display_name="Live 400 Real-Money Profile (HARD LOCKED)",
                description="Real-money execution profile locked until 90-day paper soak testing and manual operator sign-off.",
                initial_capital_usd=400.0,
                current_balance_usd=0.0,
                current_equity_usd=0.0,
                max_simultaneous_positions=2,
                max_new_positions_per_day=4,
                max_risk_per_trade_pct=0.10,  # 0.10% starting risk = $0.40
                max_risk_per_trade_usd=0.40,
                max_total_open_risk_pct=0.50,
                max_total_open_risk_usd=2.00,
                max_correlated_risk_pct=0.25,
                daily_loss_stop_pct=1.0,
                daily_loss_stop_usd=4.00,
                weekly_loss_stop_pct=3.0,
                weekly_loss_stop_usd=12.00,
                max_drawdown_halt_pct=8.0,
                max_drawdown_halt_usd=32.00,
                allow_martingale=False,
                allow_averaging_down=False,
                allow_unbounded_grid=False,
                is_live_enabled=False,  # HARD LOCKED
                is_active=False,
                ineligible_markets=["FUTURES", "BONDS", "CARBON_MARKETS"],
            ),
        }
        self.active_profile = PaperProfileType.CAPITAL_REALISTIC_400

    def get_active_profile(self) -> PaperProfileConfig:
        return self.profiles[self.active_profile]

    def set_active_profile(self, profile_type: PaperProfileType) -> PaperProfileConfig:
        if profile_type == PaperProfileType.LIVE_400_LOCKED:
            raise PermissionError("LIVE_400_LOCKED cannot be activated: 90-day paper test criteria and manual auth required.")
        self.active_profile = profile_type
        return self.profiles[self.active_profile]

    def check_market_eligibility_for_400(self, market_id: str, min_lot_notional: float) -> Tuple[bool, str]:
        """Verify if an instrument is realistically tradable with $400 capital and $1.00 risk."""
        prof = self.profiles[PaperProfileType.CAPITAL_REALISTIC_400]
        if market_id.upper() in prof.ineligible_markets:
            return False, f"INELIGIBLE_FOR_400_LIVE_CAPITAL: Contract margin too high for $400 account."

        if min_lot_notional > 500.0:  # Exceeds realistic fractional sizing
            return False, f"INELIGIBLE_FOR_400_LIVE_CAPITAL: Minimum order notional (${min_lot_notional:.2f}) exceeds account risk sizing."

        return True, "ELIGIBLE_FOR_400_LIVE_CAPITAL"


_paper_profile_manager_instance: Optional[PaperProfileManager] = None


def get_paper_profile_manager() -> PaperProfileManager:
    global _paper_profile_manager_instance
    if _paper_profile_manager_instance is None:
        _paper_profile_manager_instance = PaperProfileManager()
    return _paper_profile_manager_instance
