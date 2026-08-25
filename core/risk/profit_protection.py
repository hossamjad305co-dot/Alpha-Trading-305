"""Alpha Trading 305 - Dynamic Profit Protection Engine.

Enforces:
1. Hard Daily Loss Lock: $6.00 (1.5% NAV on $400 account capital)
2. Trailing Intraday Profit Lock: Locks in 50% of peak positive gains once daily PnL > $10.00
3. Strict Rule: FORBIDS increasing leverage or position size during winning streaks.
"""

from typing import Dict
from pydantic import BaseModel


class ProfitProtectionState(BaseModel):
    total_nav_usd: float = 400.0
    current_daily_pnl_usd: float = 17.0
    peak_daily_pnl_usd: float = 18.50
    locked_profit_floor_usd: float = 9.25  # 50% of peak PnL
    hard_daily_loss_lock_usd: float = 6.00  # -1.5% NAV max loss
    trading_status: str  # ACTIVE | PROFIT_LOCKED | LOSS_LOCKED
    leverage_expansion_permitted: bool = False  # NEVER True


class DynamicProfitProtectionEngine:
    """Master intraday profit lock and capital preservation engine."""

    def __init__(self, base_nav: float = 400.0):
        self.base_nav = base_nav
        self.hard_loss_limit_usd = 6.00  # $6.00
        self.peak_pnl_usd = 18.50
        self.current_pnl_usd = 17.00

    def evaluate_protection_state(self, current_pnl: float) -> ProfitProtectionState:
        """Evaluate intraday trailing profit floor and loss lock bounds."""
        self.current_pnl_usd = current_pnl
        if current_pnl > self.peak_pnl_usd:
            self.peak_pnl_usd = current_pnl

        # Calculate locked floor if peak PnL >= $10.00
        floor = round(self.peak_pnl_usd * 0.50, 2) if self.peak_pnl_usd >= 10.0 else 0.0

        if current_pnl <= -self.hard_loss_limit_usd:
            status = "LOSS_LOCKED"
        elif floor > 0.0 and current_pnl <= floor:
            status = "PROFIT_LOCKED"
        else:
            status = "ACTIVE"

        return ProfitProtectionState(
            total_nav_usd=self.base_nav,
            current_daily_pnl_usd=round(self.current_pnl_usd, 2),
            peak_daily_pnl_usd=round(self.peak_pnl_usd, 2),
            locked_profit_floor_usd=floor,
            hard_daily_loss_lock_usd=self.hard_loss_limit_usd,
            trading_status=status,
            leverage_expansion_permitted=False,
        )


_profit_protection_instance = DynamicProfitProtectionEngine(base_nav=400.0)


def get_profit_protection_engine() -> DynamicProfitProtectionEngine:
    """Singleton accessor for DynamicProfitProtectionEngine."""
    global _profit_protection_instance
    return _profit_protection_instance
