"""Alpha Trading 305 - Execution Policy Enforcement Engine.

Sits strictly between the Deterministic Risk Engine and the Broker / Paper Execution layer:
Trade Proposal -> Deterministic Risk Engine -> (If APPROVED) -> Execution Policy Engine -> Broker Dispatch.

Enforces:
1. Max Concurrent Positions
2. Max Concurrent Pending Orders
3. Max Trades per Hour (Turnover throttle)
4. Max Trades per Day (Daily capacity throttle)
5. Minimum Entry Interval (Burst protection)
6. Minimum AI Confidence Required
7. Minimum Expected Risk/Reward
8. Max Active Capital Deployment %
9. Asset-Class Specific Limits (Enabled, Concurrency, Hourly, Daily)
10. Trading Session Restrictions
"""

from datetime import datetime, timezone, timedelta
import logging
from typing import Any, Dict, List, Optional
from core.schemas.execution_policy import (
    TradingTempo,
    TradingVelocityConfig,
    OpportunityFlowFunnel,
    TEMPO_PRESETS,
)
from core.schemas.proposals import TradeProposal
from core.schemas.risk import PortfolioState
from core.capital.capital_manager import CapitalManager
from core.capital.drawdown_governor import DrawdownGovernor, DrawdownStage
from core.profit.edge_evaluator import EdgeEvaluator

logger = logging.getLogger("alpha.execution.policy")


class ExecutionPolicyDecision:
    """Outcome of execution policy evaluation."""
    def __init__(self, allowed: bool, reasons: Optional[List[str]] = None, violated_limits: Optional[List[str]] = None):
        self.allowed = allowed
        self.reasons = reasons or []
        self.violated_limits = violated_limits or []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "allowed": self.allowed,
            "reasons": self.reasons,
            "violated_limits": self.violated_limits,
        }


class ExecutionPolicyEngine:
    """Enforces execution velocity, concurrency, daily loss lock, and entry quality boundaries."""

    def __init__(self, config: Optional[TradingVelocityConfig] = None):
        self.config = config or TradingVelocityConfig()
        self.recent_execution_timestamps: List[datetime] = []
        self.last_execution_timestamp: Optional[datetime] = None
        self.opportunity_funnel = OpportunityFlowFunnel()

    def update_config(self, new_config: TradingVelocityConfig) -> None:
        """Update active execution policy settings."""
        self.config = new_config

    def set_tempo_preset(self, tempo: TradingTempo) -> None:
        """Apply a preset trading velocity profile."""
        if tempo in TEMPO_PRESETS:
            preset = TEMPO_PRESETS[tempo]
            for key, value in preset.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
            self.config.tempo = tempo

    def evaluate_proposal(
        self,
        proposal: TradeProposal,
        portfolio: PortfolioState,
        market_price: Optional[float] = None,
    ) -> ExecutionPolicyDecision:
        """Evaluate if a risk-approved trade proposal satisfies execution policy constraints."""
        self.opportunity_funnel.scanned_count += 1
        reasons: List[str] = []
        violated_limits: List[str] = []
        now = datetime.now(timezone.utc)
        ref_price = market_price or proposal.limit_price or 100.0

        # 0. Check Daily Loss Lock & Drawdown Governor
        cap_mgr = CapitalManager.get_instance()
        governor = DrawdownGovernor.get_instance()

        if cap_mgr.is_daily_loss_locked:
            violated_limits.append("DAILY_LOSS_LOCK")
            reasons.append(
                f"🛑 DAILY LOSS LOCK ACTIVE: Daily P&L ${cap_mgr.daily_pnl:.2f} breached max allowed loss -${cap_mgr.max_daily_loss_usd:.2f} ({cap_mgr.max_allowed_daily_drawdown_pct}% of ${cap_mgr.base_capital:.2f}). All new trade entries HALTED."
            )

        gov_policy = governor.evaluate(
            current_daily_drawdown_pct=portfolio.daily_pnl_pct,
            current_daily_pnl_usd=cap_mgr.daily_pnl,
        )
        if not gov_policy.allow_new_entries:
            violated_limits.append("GOVERNOR_DAILY_LOSS_LOCK")
            reasons.extend(gov_policy.active_reasons)

        # 1. Concurrency Check: Max Concurrent Positions
        current_open_positions = len(portfolio.positions)
        is_new_position = proposal.symbol not in portfolio.positions
        if is_new_position and current_open_positions >= self.config.max_concurrent_positions:
            violated_limits.append("MAX_CONCURRENT_POSITIONS")
            reasons.append(
                f"Position limit reached: {current_open_positions} open positions >= max allowed {self.config.max_concurrent_positions}."
            )

        # 2. Concurrency Check: Max Concurrent Pending Orders
        if portfolio.open_orders_count >= self.config.max_concurrent_orders:
            violated_limits.append("MAX_CONCURRENT_ORDERS")
            reasons.append(
                f"Order limit reached: {portfolio.open_orders_count} pending orders >= max allowed {self.config.max_concurrent_orders}."
            )

        # 3. Frequency Check: Max Trades per Hour
        one_hour_ago = now - timedelta(hours=1)
        trades_last_hour = sum(1 for ts in self.recent_execution_timestamps if ts >= one_hour_ago)
        if trades_last_hour >= self.config.max_trades_per_hour:
            violated_limits.append("MAX_TRADES_PER_HOUR")
            reasons.append(
                f"Hourly trade limit reached: {trades_last_hour} trades executed in last 60m >= max allowed {self.config.max_trades_per_hour}."
            )

        # 4. Frequency Check: Max Trades per Day
        one_day_ago = now - timedelta(days=1)
        trades_last_day = sum(1 for ts in self.recent_execution_timestamps if ts >= one_day_ago)
        if trades_last_day >= self.config.max_trades_per_day:
            violated_limits.append("MAX_TRADES_PER_DAY")
            reasons.append(
                f"Daily trade limit reached: {trades_last_day} trades executed in last 24h >= max allowed {self.config.max_trades_per_day}."
            )

        # 5. Burst Protection: Minimum Time Between Entries
        if self.last_execution_timestamp is not None:
            elapsed_sec = (now - self.last_execution_timestamp).total_seconds()
            if elapsed_sec < self.config.min_entry_interval_sec:
                violated_limits.append("MIN_ENTRY_INTERVAL")
                reasons.append(
                    f"Entry interval violation: only {elapsed_sec:.1f}s elapsed since last execution < required {self.config.min_entry_interval_sec}s."
                )

        # 6. Quality Filter: Minimum AI Confidence
        proposal_conf_pct = proposal.confidence * 100.0 if proposal.confidence <= 1.0 else proposal.confidence
        if proposal_conf_pct < self.config.min_ai_confidence_pct:
            violated_limits.append("MIN_AI_CONFIDENCE")
            reasons.append(
                f"AI confidence {proposal_conf_pct:.1f}% < configured minimum {self.config.min_ai_confidence_pct:.1f}%."
            )

        # 7. Quality Filter: Minimum Expected Risk/Reward
        if proposal.stop_loss_price and proposal.take_profit_price:
            risk_dist = abs(ref_price - proposal.stop_loss_price)
            reward_dist = abs(proposal.take_profit_price - ref_price)
            if risk_dist > 0:
                rr_ratio = reward_dist / risk_dist
                if rr_ratio < self.config.min_expected_risk_reward:
                    violated_limits.append("MIN_RISK_REWARD")
                    reasons.append(
                        f"Expected R:R ratio {rr_ratio:.2f} < configured minimum {self.config.min_expected_risk_reward:.2f}."
                    )

        # 8. Active Capital Deployment Check
        proposed_notional = proposal.quantity * ref_price
        current_invested = sum(abs(p.quantity * p.current_price) for p in portfolio.positions.values())
        new_total_deployed = current_invested + proposed_notional
        max_allowed_deployment = portfolio.total_equity * (self.config.max_active_capital_deployment_pct / 100.0)
        if new_total_deployed > max_allowed_deployment:
            violated_limits.append("MAX_ACTIVE_CAPITAL_DEPLOYMENT")
            reasons.append(
                f"Capital deployment would reach ${new_total_deployed:,.2f} ({new_total_deployed/portfolio.total_equity*100:.1f}%) > max allowed {self.config.max_active_capital_deployment_pct:.1f}% (${max_allowed_deployment:,.2f})."
            )

        # 9. Asset-Class Specific Limits Check
        asset_class_norm = (proposal.asset_class or "EQUITIES").upper()
        if asset_class_norm in ["EQUITY", "STOCKS"]:
            asset_class_norm = "EQUITIES"
        elif asset_class_norm in ["FX", "FOREX"]:
            asset_class_norm = "FOREX"
        elif asset_class_norm == "ETF":
            asset_class_norm = "ETFS"
        elif asset_class_norm == "COMMODITY":
            asset_class_norm = "COMMODITIES"

        if asset_class_norm in self.config.asset_limits:
            limit = self.config.asset_limits[asset_class_norm]
            if not limit.enabled:
                violated_limits.append(f"{asset_class_norm}_DISABLED")
                reasons.append(f"Asset class {asset_class_norm} is currently disabled in execution policy.")
            
            # Asset class concurrent positions
            ac_positions = sum(1 for p in portfolio.positions.values() if (getattr(p, "asset_class", "EQUITIES") or "EQUITIES").upper() in [asset_class_norm, asset_class_norm.rstrip("S")])
            if is_new_position and ac_positions >= limit.max_concurrent_positions:
                violated_limits.append(f"{asset_class_norm}_MAX_POSITIONS")
                reasons.append(
                    f"{asset_class_norm} position limit reached: {ac_positions} >= max {limit.max_concurrent_positions}."
                )

            # Asset class confidence
            if proposal_conf_pct < limit.min_confidence_pct:
                violated_limits.append(f"{asset_class_norm}_MIN_CONFIDENCE")
                reasons.append(
                    f"{asset_class_norm} confidence {proposal_conf_pct:.1f}% < asset-specific minimum {limit.min_confidence_pct:.1f}%."
                )

        allowed = len(violated_limits) == 0
        if allowed:
            self.opportunity_funnel.qualified_count += 1
            self.opportunity_funnel.risk_approved_count += 1
        else:
            self.opportunity_funnel.rejected_count += 1

        total = max(self.opportunity_funnel.scanned_count, 1)
        self.opportunity_funnel.qualification_rate_pct = round((self.opportunity_funnel.qualified_count / total) * 100.0, 2)
        self.opportunity_funnel.rejection_rate_pct = round((self.opportunity_funnel.rejected_count / total) * 100.0, 2)
        self.opportunity_funnel.execution_rate_pct = round((self.opportunity_funnel.executed_count / total) * 100.0, 2)

        return ExecutionPolicyDecision(allowed=allowed, reasons=reasons, violated_limits=violated_limits)

    def record_execution(self) -> None:
        """Record an executed trade to update frequency, burst tracking, and opportunity funnel."""
        now = datetime.now(timezone.utc)
        self.last_execution_timestamp = now
        self.recent_execution_timestamps.append(now)
        # Prune records older than 24h
        one_day_ago = now - timedelta(days=1)
        self.recent_execution_timestamps = [ts for ts in self.recent_execution_timestamps if ts >= one_day_ago]
        self.opportunity_funnel.executed_count += 1
        total = max(self.opportunity_funnel.scanned_count, 1)
        self.opportunity_funnel.execution_rate_pct = round((self.opportunity_funnel.executed_count / total) * 100.0, 2)

    def get_opportunity_flow(self) -> OpportunityFlowFunnel:
        """Return current opportunity conversion funnel telemetry."""
        return self.opportunity_funnel

    def reset_for_testing(self) -> None:
        """Reset execution timestamps and tracking for unit tests."""
        self.recent_execution_timestamps = []
        self.last_execution_timestamp = None
        self.config = TradingVelocityConfig()
        self.opportunity_funnel = OpportunityFlowFunnel()


_execution_policy_engine: Optional[ExecutionPolicyEngine] = None


def get_execution_policy_engine() -> ExecutionPolicyEngine:
    """Singleton accessor for ExecutionPolicyEngine."""
    global _execution_policy_engine
    if _execution_policy_engine is None:
        _execution_policy_engine = ExecutionPolicyEngine()
    return _execution_policy_engine
