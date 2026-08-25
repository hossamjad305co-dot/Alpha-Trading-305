"""Alpha Trading 305 - Centralized Capital Management Engine.

Single Authoritative Backend Source for Account Capital ($400.00 Baseline),
Deployment Ratios, Realized/Unrealized P&L, and Daily Loss Limit Tracking.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("alpha.capital.manager")


class CapitalTelemetry(BaseModel):
    """Immutable real-time capital state snapshot."""
    account_capital: float = Field(default=400.0, description="Base total account equity ($400.00 baseline)")
    cash_balance: float = Field(default=400.0, description="Unencumbered liquid cash balance")
    available_capital: float = Field(default=400.0, description="Available capital for new trade allocations")
    deployed_capital: float = Field(default=0.0, description="Capital actively committed to open positions")
    reserved_capital: float = Field(default=0.0, description="Capital reserved for pending limit orders and margin buffer")
    unrealized_pnl: float = Field(default=0.0, description="Mark-to-market unrealized P&L from open positions")
    realized_pnl: float = Field(default=0.0, description="Cumulative realized P&L from closed positions")
    daily_pnl: float = Field(default=0.0, description="Total daily P&L (realized + unrealized)")
    daily_return_pct: float = Field(default=0.0, description="Daily percentage return relative to base capital")
    peak_equity: float = Field(default=400.0, description="Highest high-watermark equity observed")
    current_drawdown_pct: float = Field(default=0.0, description="Current drawdown percentage from peak equity")
    current_drawdown_usd: float = Field(default=0.0, description="Current drawdown in USD from peak equity")
    max_allowed_daily_drawdown_pct: float = Field(default=1.5, description="Configurable max daily drawdown limit % (default 1.5%)")
    max_daily_loss_usd: float = Field(default=6.0, description="Absolute maximum daily dollar loss allowed ($6.00 on $400)")
    remaining_daily_loss_budget_usd: float = Field(default=6.0, description="Remaining loss budget before Daily Loss Lock triggers")
    capital_utilization_pct: float = Field(default=0.0, description="Percentage of account capital actively deployed")
    is_daily_loss_locked: bool = Field(default=False, description="Whether Daily Loss Lock is active halting new trades")
    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CapitalManager:
    """Authoritative singleton managing platform capital, margin, and daily loss boundaries."""

    _instance: Optional["CapitalManager"] = None

    def __init__(
        self,
        base_capital: float = 400.0,
        max_daily_drawdown_pct: float = 1.5,
        reserve_buffer_pct: float = 5.0,
    ):
        self.base_capital = float(base_capital)
        self.max_daily_drawdown_pct = float(max_daily_drawdown_pct)
        self.reserve_buffer_pct = float(reserve_buffer_pct)

        # Dynamic State
        self.cash_balance = self.base_capital
        self.deployed_capital = 0.0
        self.reserved_capital = 0.0
        self.unrealized_pnl = 0.0
        self.realized_pnl = 0.0
        self.daily_realized_pnl = 0.0
        self.peak_equity = self.base_capital
        self.is_daily_loss_locked = False
        self.daily_loss_lock_timestamp: Optional[datetime] = None

    @classmethod
    def get_instance(cls, base_capital: float = 400.0) -> "CapitalManager":
        if cls._instance is None:
            cls._instance = cls(base_capital=base_capital)
        return cls._instance

    @classmethod
    def reset_for_testing(cls, base_capital: float = 400.0) -> "CapitalManager":
        """Reset state cleanly for deterministic unit testing."""
        cls._instance = cls(base_capital=base_capital)
        return cls._instance

    @property
    def total_equity(self) -> float:
        """Total current equity = cash + deployed notional + unrealized P&L."""
        return max(0.0, self.cash_balance + self.deployed_capital + self.unrealized_pnl)

    @property
    def daily_pnl(self) -> float:
        """Total daily P&L = daily realized P&L + current unrealized P&L."""
        return self.daily_realized_pnl + self.unrealized_pnl

    @property
    def max_allowed_daily_drawdown_pct(self) -> float:
        """Alias for max_daily_drawdown_pct."""
        return self.max_daily_drawdown_pct

    @property
    def max_daily_loss_usd(self) -> float:
        """Configured maximum dollar loss allowed for the day (e.g. $6.00 for 1.5% on $400)."""
        return (self.max_daily_drawdown_pct / 100.0) * self.base_capital

    def update_state(
        self,
        deployed_capital: Optional[float] = None,
        unrealized_pnl: Optional[float] = None,
        realized_pnl_delta: Optional[float] = None,
        reserved_capital: Optional[float] = None,
    ) -> CapitalTelemetry:
        """Update active positions and P&L metrics, enforcing high-watermark and Daily Loss Lock."""
        if deployed_capital is not None:
            self.deployed_capital = max(0.0, float(deployed_capital))
        if unrealized_pnl is not None:
            self.unrealized_pnl = float(unrealized_pnl)
        if reserved_capital is not None:
            self.reserved_capital = max(0.0, float(reserved_capital))
        if realized_pnl_delta is not None:
            delta = float(realized_pnl_delta)
            self.realized_pnl += delta
            self.daily_realized_pnl += delta
            self.cash_balance += delta

        current_equity = self.total_equity
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity

        # Evaluate Daily Loss Lock Condition
        # If daily PnL <= -max_daily_loss_usd (e.g. -$6.00), lock immediately
        if self.daily_pnl <= -abs(self.max_daily_loss_usd):
            if not self.is_daily_loss_locked:
                self.is_daily_loss_locked = True
                self.daily_loss_lock_timestamp = datetime.now(timezone.utc)
                logger.critical(
                    f"🛑 DAILY LOSS LOCK TRIGGERED: Daily P&L ${self.daily_pnl:.2f} breached max allowed loss -${self.max_daily_loss_usd:.2f} ({self.max_daily_drawdown_pct}% of ${self.base_capital:.2f}). All new trade entries HALTED."
                )

        return self.get_telemetry()

    def get_telemetry(self) -> CapitalTelemetry:
        """Compute full capital telemetry snapshot."""
        current_eq = self.total_equity
        drawdown_usd = max(0.0, self.peak_equity - current_eq)
        drawdown_pct = (drawdown_usd / self.peak_equity * 100.0) if self.peak_equity > 0 else 0.0

        daily_ret_pct = (self.daily_pnl / self.base_capital * 100.0) if self.base_capital > 0 else 0.0
        remaining_loss_budget = max(0.0, self.max_daily_loss_usd + self.daily_pnl)

        avail_cap = max(0.0, self.cash_balance - self.reserved_capital)
        util_pct = (self.deployed_capital / current_eq * 100.0) if current_eq > 0 else 0.0

        return CapitalTelemetry(
            account_capital=round(self.base_capital, 2),
            cash_balance=round(self.cash_balance, 2),
            available_capital=round(avail_cap, 2),
            deployed_capital=round(self.deployed_capital, 2),
            reserved_capital=round(self.reserved_capital, 2),
            unrealized_pnl=round(self.unrealized_pnl, 2),
            realized_pnl=round(self.realized_pnl, 2),
            daily_pnl=round(self.daily_pnl, 2),
            daily_return_pct=round(daily_ret_pct, 2),
            peak_equity=round(self.peak_equity, 2),
            current_drawdown_pct=round(drawdown_pct, 2),
            current_drawdown_usd=round(drawdown_usd, 2),
            max_allowed_daily_drawdown_pct=round(self.max_daily_drawdown_pct, 2),
            max_daily_loss_usd=round(self.max_daily_loss_usd, 2),
            remaining_daily_loss_budget_usd=round(remaining_loss_budget, 2),
            capital_utilization_pct=round(util_pct, 2),
            is_daily_loss_locked=self.is_daily_loss_locked,
        )

    def reset_daily_metrics(self) -> None:
        """Reset intraday loss metrics at session boundary (00:00 UTC)."""
        self.daily_realized_pnl = 0.0
        self.is_daily_loss_locked = False
        self.daily_loss_lock_timestamp = None
        logger.info("Daily capital loss metrics reset for new session.")


def get_capital_manager() -> CapitalManager:
    """Global accessor for authoritative CapitalManager."""
    return CapitalManager.get_instance()
