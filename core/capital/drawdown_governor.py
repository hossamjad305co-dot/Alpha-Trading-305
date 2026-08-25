"""Alpha Trading 305 - Deterministic Drawdown Governor & Profit Protection Engine.

Implements:
1. Multi-Stage Drawdown Ladder (Normal -> Reduced -> Defensive -> Emergency -> Daily Loss Lock)
2. Intraday Profit Protection (Normal -> Protected -> Locked Profit)
3. Anti-Revenge Trading & Consecutive Loss Safeguards
"""

from datetime import datetime, timezone
from enum import Enum
import logging
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("alpha.capital.governor")


class DrawdownStage(str, Enum):
    NORMAL = "NORMAL"                  # 0.00% - 0.50% DD
    REDUCED_RISK = "REDUCED_RISK"      # 0.50% - 1.00% DD
    DEFENSIVE = "DEFENSIVE"            # 1.00% - 1.25% DD
    EMERGENCY = "EMERGENCY"            # 1.25% - 1.50% DD
    DAILY_LOSS_LOCK = "DAILY_LOSS_LOCK"# >= 1.50% DD ($6.00 on $400)


class ProfitProtectionMode(str, Enum):
    NORMAL = "NORMAL"                  # Standard execution
    PROTECTED = "PROTECTED"            # Intraday gain >= +1.5%, protecting 50% of gains
    LOCKED_PROFIT = "LOCKED_PROFIT"    # Intraday gain >= +3.0%, trailing locked profit floor


class GovernorPolicy(BaseModel):
    """Dynamic risk constraints imposed by Drawdown Governor."""
    stage: DrawdownStage = DrawdownStage.NORMAL
    position_size_multiplier: float = 1.0      # 1.0 -> 0.75 -> 0.50 -> 0.25 -> 0.0
    min_trade_quality_score: float = 68.0      # Scaled hurdle (68 -> 74 -> 80 -> 86 -> 100)
    min_expected_risk_reward: float = 1.70     # Scaled R:R (1.70 -> 1.90 -> 2.20 -> 2.50)
    max_capital_deployment_pct: float = 60.0   # Scaled cap (60% -> 45% -> 30% -> 15% -> 0%)
    velocity_multiplier: float = 1.0           # Scaled velocity
    allow_new_entries: bool = True
    active_reasons: List[str] = Field(default_factory=list)


class DrawdownGovernor:
    """Deterministic governor adapting risk parameters dynamically to drawdown and profit."""

    _instance: Optional["DrawdownGovernor"] = None

    def __init__(
        self,
        daily_loss_limit_pct: float = 1.5,
        base_capital: float = 400.0,
    ):
        self.daily_loss_limit_pct = float(daily_loss_limit_pct)
        self.base_capital = float(base_capital)
        self.consecutive_losses: int = 0
        self.peak_daily_profit_usd: float = 0.0
        self.profit_protection_mode: ProfitProtectionMode = ProfitProtectionMode.NORMAL

    @classmethod
    def get_instance(cls, daily_loss_limit_pct: float = 1.5, base_capital: float = 400.0) -> "DrawdownGovernor":
        if cls._instance is None:
            cls._instance = cls(daily_loss_limit_pct=daily_loss_limit_pct, base_capital=base_capital)
        return cls._instance

    @classmethod
    def reset_for_testing(cls) -> "DrawdownGovernor":
        cls._instance = cls()
        return cls._instance

    def record_trade_outcome(self, net_pnl: float) -> None:
        """Track consecutive loss streaks to prevent revenge trading."""
        if net_pnl < 0:
            self.consecutive_losses += 1
            logger.warning(f"Consecutive loss count increased to {self.consecutive_losses}")
        elif net_pnl > 0:
            self.consecutive_losses = 0

    def evaluate(self, current_daily_drawdown_pct: float, current_daily_pnl_usd: float) -> GovernorPolicy:
        """Evaluate active Drawdown Governor stage and profit protection policies."""
        reasons = []
        dd = abs(current_daily_drawdown_pct)

        # 1. Update Peak Daily Profit & Profit Protection
        if current_daily_pnl_usd > self.peak_daily_profit_usd:
            self.peak_daily_profit_usd = current_daily_pnl_usd

        profit_pct = (current_daily_pnl_usd / self.base_capital) * 100.0
        if profit_pct >= 3.0:
            self.profit_protection_mode = ProfitProtectionMode.LOCKED_PROFIT
            reasons.append(f"Profit Protection: LOCKED_PROFIT active (+{profit_pct:.1f}% daily gain).")
        elif profit_pct >= 1.5:
            self.profit_protection_mode = ProfitProtectionMode.PROTECTED
            reasons.append(f"Profit Protection: PROTECTED active (+{profit_pct:.1f}% daily gain).")
        else:
            self.profit_protection_mode = ProfitProtectionMode.NORMAL

        # 2. Evaluate Drawdown Stage Ladder
        if dd >= self.daily_loss_limit_pct or current_daily_pnl_usd <= -((self.daily_loss_limit_pct / 100.0) * self.base_capital):
            stage = DrawdownStage.DAILY_LOSS_LOCK
            policy = GovernorPolicy(
                stage=stage,
                position_size_multiplier=0.0,
                min_trade_quality_score=100.0,
                min_expected_risk_reward=3.0,
                max_capital_deployment_pct=0.0,
                velocity_multiplier=0.0,
                allow_new_entries=False,
                active_reasons=[f"🛑 DAILY LOSS LOCK: Drawdown {dd:.2f}% >= hard limit {self.daily_loss_limit_pct:.2f}% ($6.00). All new trade entries blocked."],
            )
            return policy

        elif dd >= 1.25:
            stage = DrawdownStage.EMERGENCY
            reasons.append(f"EMERGENCY DRAWDOWN: {dd:.2f}% DD. Sizing clamped to 25%, min quality 86.")
            policy = GovernorPolicy(
                stage=stage,
                position_size_multiplier=0.25,
                min_trade_quality_score=86.0,
                min_expected_risk_reward=2.50,
                max_capital_deployment_pct=15.0,
                velocity_multiplier=0.3,
                allow_new_entries=True,
                active_reasons=reasons,
            )

        elif dd >= 1.00:
            stage = DrawdownStage.DEFENSIVE
            reasons.append(f"DEFENSIVE DRAWDOWN: {dd:.2f}% DD. Sizing clamped to 50%, min quality 80.")
            policy = GovernorPolicy(
                stage=stage,
                position_size_multiplier=0.50,
                min_trade_quality_score=80.0,
                min_expected_risk_reward=2.20,
                max_capital_deployment_pct=30.0,
                velocity_multiplier=0.5,
                allow_new_entries=True,
                active_reasons=reasons,
            )

        elif dd >= 0.50:
            stage = DrawdownStage.REDUCED_RISK
            reasons.append(f"REDUCED RISK: {dd:.2f}% DD. Sizing clamped to 75%, min quality 74.")
            policy = GovernorPolicy(
                stage=stage,
                position_size_multiplier=0.75,
                min_trade_quality_score=74.0,
                min_expected_risk_reward=1.90,
                max_capital_deployment_pct=45.0,
                velocity_multiplier=0.75,
                allow_new_entries=True,
                active_reasons=reasons,
            )

        else:
            stage = DrawdownStage.NORMAL
            policy = GovernorPolicy(
                stage=stage,
                position_size_multiplier=1.0,
                min_trade_quality_score=68.0,
                min_expected_risk_reward=1.70,
                max_capital_deployment_pct=60.0,
                velocity_multiplier=1.0,
                allow_new_entries=True,
                active_reasons=["Normal operations within standard parameters."] if not reasons else reasons,
            )

        # 3. Apply Anti-Revenge Consecutive Loss Safeguard
        if self.consecutive_losses >= 5:
            policy.position_size_multiplier = min(policy.position_size_multiplier, 0.40)
            policy.min_trade_quality_score = max(policy.min_trade_quality_score, 82.0)
            policy.active_reasons.append(f"Anti-Revenge Safeguard: {self.consecutive_losses} consecutive losses. Sizing capped to 40%.")
        elif self.consecutive_losses >= 3:
            policy.position_size_multiplier = min(policy.position_size_multiplier, 0.70)
            policy.min_trade_quality_score = max(policy.min_trade_quality_score, 75.0)
            policy.active_reasons.append(f"Anti-Revenge Safeguard: {self.consecutive_losses} consecutive losses. Sizing capped to 70%.")

        return policy


def get_drawdown_governor() -> DrawdownGovernor:
    """Global accessor for DrawdownGovernor."""
    return DrawdownGovernor.get_instance()
