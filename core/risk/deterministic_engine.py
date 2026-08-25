"""Alpha Trading 305 - Deterministic Pre-Trade Risk Engine.

Pure, isolated, deterministic rule-based evaluation of all trade proposals.
Every trade MUST pass all 10 invariant checks before order generation.
AI agents and LLMs have ZERO authority inside this engine.
"""

from datetime import datetime, timezone
import math
from typing import Any, Dict, List, Optional, Tuple
from core.risk.kill_switch import kill_switch
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import (
    PortfolioState,
    PositionState,
    RiskCheckName,
    RiskConfiguration,
    RiskDecision,
    RiskEvaluationResult,
)


class DeterministicRiskEngine:
    """Institutional-grade deterministic pre-trade risk engine enforcing hard invariants."""

    def __init__(self, config: Optional[RiskConfiguration] = None):
        self.config = config or RiskConfiguration()

    def evaluate(
        self,
        proposal: TradeProposal,
        portfolio: PortfolioState,
        market_price: Optional[float] = None,
    ) -> RiskEvaluationResult:
        """Deterministically evaluate a trade proposal against the 10 pre-trade invariants.

        Returns:
            RiskEvaluationResult: APPROVE, REJECT, or ADJUST with explicit violation reasons.
        """
        passed_checks: List[str] = []
        failed_checks: List[str] = []
        adjusted_checks: List[str] = []
        reasons: List[str] = []

        # Determine effective reference price
        if proposal.limit_price is not None:
            ref_price = proposal.limit_price
        elif market_price is not None:
            ref_price = market_price
        else:
            ref_price = 100.0

        current_qty = proposal.quantity
        allocated_qty = current_qty

        # ======================================================================
        # CHECK 1: Master Emergency Kill Switch
        # ======================================================================
        if kill_switch.is_active:
            failed_checks.append(RiskCheckName.MASTER_KILL_SWITCH.value)
            reasons.append(f"Master Kill Switch is ACTIVE ({kill_switch.get_status().get('reason', 'EMERGENCY_HALT')})")
            return self._build_result(
                proposal=proposal,
                decision=RiskDecision.REJECT,
                proposed_qty=current_qty,
                approved_qty=0.0,
                ref_price=ref_price,
                passed=passed_checks,
                failed=failed_checks,
                adjusted=adjusted_checks,
                reasons=reasons,
                portfolio=portfolio,
            )
        passed_checks.append(RiskCheckName.MASTER_KILL_SWITCH.value)

        # ======================================================================
        # CHECK 2: Daily and Peak-to-Trough Drawdown Limits
        # ======================================================================
        if portfolio.daily_pnl_pct <= -abs(self.config.max_daily_drawdown_pct):
            failed_checks.append(RiskCheckName.DAILY_DRAWDOWN_LIMIT.value)
            reasons.append(
                f"Daily drawdown limit breached: current {portfolio.daily_pnl_pct*100:.2f}% <= max allowed -{self.config.max_daily_drawdown_pct*100:.2f}%"
            )
        elif portfolio.peak_to_trough_drawdown_pct <= -abs(self.config.max_total_drawdown_pct):
            failed_checks.append(RiskCheckName.DAILY_DRAWDOWN_LIMIT.value)
            reasons.append(
                f"Total peak-to-trough drawdown limit breached: current {portfolio.peak_to_trough_drawdown_pct*100:.2f}% <= max allowed -{self.config.max_total_drawdown_pct*100:.2f}%"
            )
        else:
            passed_checks.append(RiskCheckName.DAILY_DRAWDOWN_LIMIT.value)

        # ======================================================================
        # CHECK 3: Gross Leverage Cap
        # ======================================================================
        current_gross_exposure = sum(
            abs(p.quantity * p.current_price) for p in portfolio.positions.values()
        )
        proposed_notional = allocated_qty * ref_price
        new_gross_exposure = current_gross_exposure + proposed_notional
        new_gross_leverage = new_gross_exposure / max(portfolio.total_equity, 1.0)

        if new_gross_leverage > self.config.max_gross_leverage:
            # Check if we can clamp quantity to fit maximum leverage
            max_allowed_notional = max(0.0, (self.config.max_gross_leverage * portfolio.total_equity) - current_gross_exposure)
            if max_allowed_notional > 0:
                max_qty = max_allowed_notional / ref_price
                if max_qty < allocated_qty:
                    allocated_qty = max_qty
                    adjusted_checks.append(RiskCheckName.GROSS_LEVERAGE_CAP.value)
                    reasons.append(f"Size adjusted to adhere to gross leverage cap ({self.config.max_gross_leverage:.1f}x)")
                else:
                    passed_checks.append(RiskCheckName.GROSS_LEVERAGE_CAP.value)
            else:
                failed_checks.append(RiskCheckName.GROSS_LEVERAGE_CAP.value)
                reasons.append(
                    f"Gross leverage limit breached: resulting {new_gross_leverage:.2f}x > max allowed {self.config.max_gross_leverage:.2f}x"
                )
        else:
            passed_checks.append(RiskCheckName.GROSS_LEVERAGE_CAP.value)

        # ======================================================================
        # CHECK 4: Single Position Concentration Limit (% NAV)
        # ======================================================================
        existing_pos = portfolio.positions.get(proposal.symbol)
        existing_val = (existing_pos.quantity * existing_pos.current_price) if existing_pos else 0.0
        max_allowed_single_val = portfolio.total_equity * self.config.max_single_position_pct
        rem_single_val = max(0.0, max_allowed_single_val - existing_val)

        if (existing_val + (allocated_qty * ref_price)) > max_allowed_single_val:
            if rem_single_val > 0.0:
                max_single_qty = rem_single_val / ref_price
                if max_single_qty < allocated_qty:
                    allocated_qty = max_single_qty
                    adjusted_checks.append(RiskCheckName.POSITION_CONCENTRATION_LIMIT.value)
                    reasons.append(
                        f"Size clamped to respect max single position allocation ({self.config.max_single_position_pct*100:.1f}% NAV)"
                    )
            else:
                failed_checks.append(RiskCheckName.POSITION_CONCENTRATION_LIMIT.value)
                reasons.append(
                    f"Position concentration limit reached for {proposal.symbol} ({self.config.max_single_position_pct*100:.1f}% NAV)"
                )
        else:
            passed_checks.append(RiskCheckName.POSITION_CONCENTRATION_LIMIT.value)

        # ======================================================================
        # CHECK 5: Asset Class & Sector Exposure Limits
        # ======================================================================
        asset_cls = (proposal.asset_class or "EQUITY").upper()
        
        # Asset Class Enablement Check
        if asset_cls in ["FX", "FOREX"] and not self.config.forex_enabled:
            failed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
            reasons.append("Forex asset class trading is disabled by operator policy")
        elif asset_cls in ["EQUITY", "STOCKS"] and not self.config.stocks_enabled:
            failed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
            reasons.append("Stocks asset class trading is disabled by operator policy")
        elif asset_cls == "CRYPTO" and not self.config.crypto_enabled:
            failed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
            reasons.append("Crypto asset class trading is disabled by operator policy")
        elif asset_cls in ["FX", "FOREX"]:
            existing_fx_val = sum(
                abs(p.quantity * p.current_price)
                for p in portfolio.positions.values()
                if p.asset_class in ["FX", "FOREX"]
            )
            max_fx_val = portfolio.total_equity * self.config.max_forex_exposure_pct
            rem_fx_val = max(0.0, max_fx_val - existing_fx_val)
            if (existing_fx_val + (allocated_qty * ref_price)) > max_fx_val:
                failed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
                reasons.append(
                    f"Aggregate Forex exposure limit reached: projected ${existing_fx_val + (allocated_qty * ref_price):.2f} > max allowed ${max_fx_val:.2f} ({self.config.max_forex_exposure_pct*100:.1f}% NAV)"
                )
            else:
                passed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
        elif asset_cls in ["EQUITY", "STOCKS"]:
            if self.config.max_stocks_exposure_pct is not None and self.config.max_stocks_exposure_pct < 1.0:
                existing_stocks_val = sum(
                    abs(p.quantity * p.current_price)
                    for p in portfolio.positions.values()
                    if p.asset_class in ["EQUITY", "STOCKS"] or not p.asset_class
                )
                max_stocks_val = portfolio.total_equity * self.config.max_stocks_exposure_pct
                if (existing_stocks_val + (allocated_qty * ref_price)) > max_stocks_val:
                    failed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
                    reasons.append(
                        f"Aggregate Stocks exposure limit reached: projected ${existing_stocks_val + (allocated_qty * ref_price):.2f} > max allowed ${max_stocks_val:.2f} ({self.config.max_stocks_exposure_pct*100:.1f}% NAV)"
                    )
                else:
                    passed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
            else:
                passed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
        elif asset_cls == "CRYPTO":
            existing_crypto_val = sum(
                abs(p.quantity * p.current_price)
                for p in portfolio.positions.values()
                if p.asset_class == "CRYPTO"
            )
            max_crypto_val = portfolio.total_equity * self.config.max_crypto_exposure_pct
            rem_crypto_val = max(0.0, max_crypto_val - existing_crypto_val)
            if (existing_crypto_val + (allocated_qty * ref_price)) > max_crypto_val:
                if rem_crypto_val > 0.0:
                    max_crypto_qty = rem_crypto_val / ref_price
                    if max_crypto_qty < allocated_qty:
                        allocated_qty = max_crypto_qty
                        adjusted_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
                        reasons.append(
                            f"Size clamped to respect aggregate crypto exposure limit ({self.config.max_crypto_exposure_pct*100:.1f}% NAV)"
                        )
                else:
                    failed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
                    reasons.append(
                        f"Aggregate crypto exposure limit reached ({self.config.max_crypto_exposure_pct*100:.1f}% NAV)"
                    )
            else:
                passed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)
        else:
            passed_checks.append(RiskCheckName.EXPOSURE_LIMITS.value)


        # ======================================================================
        # CHECK 6: Position Size & ADV Liquidity Limits
        # ======================================================================
        # Absolute Dollar Cap Check
        if (allocated_qty * ref_price) > self.config.max_order_dollar_value:
            max_dollar_qty = self.config.max_order_dollar_value / ref_price
            if max_dollar_qty < allocated_qty:
                allocated_qty = max_dollar_qty
                adjusted_checks.append(RiskCheckName.POSITION_SIZE_ADV_LIMIT.value)
                reasons.append(f"Size clamped to max single order dollar value (${self.config.max_order_dollar_value:,.2f})")
            else:
                passed_checks.append(RiskCheckName.POSITION_SIZE_ADV_LIMIT.value)
        # ADV Liquidity Check if ADV data is provided in metadata
        adv_shares = proposal.metadata.get("adv_20d_shares")
        if adv_shares and adv_shares > 0:
            max_adv_qty = adv_shares * self.config.max_order_adv_pct
            if allocated_qty > max_adv_qty:
                allocated_qty = max_adv_qty
                adjusted_checks.append(RiskCheckName.POSITION_SIZE_ADV_LIMIT.value)
                reasons.append(f"Size clamped to 20-day ADV participation cap ({self.config.max_order_adv_pct*100:.1f}% ADV)")
        else:
            passed_checks.append(RiskCheckName.POSITION_SIZE_ADV_LIMIT.value)

        # ======================================================================
        # CHECK 7: Order & Price Sanity Validation
        # ======================================================================
        if proposal.quantity <= 0.0 or math.isnan(proposal.quantity) or math.isinf(proposal.quantity):
            failed_checks.append(RiskCheckName.ORDER_VALIDATION.value)
            reasons.append("Order validation failed: quantity must be strictly positive and finite")
        elif ref_price <= 0.0 or math.isnan(ref_price) or math.isinf(ref_price):
            failed_checks.append(RiskCheckName.ORDER_VALIDATION.value)
            reasons.append("Order validation failed: price must be strictly positive and finite")
        elif self.config.require_stop_loss and not proposal.stop_loss_price:
            failed_checks.append(RiskCheckName.ORDER_VALIDATION.value)
            reasons.append("Order validation failed: mandatory stop-loss price is missing")
        else:
            passed_checks.append(RiskCheckName.ORDER_VALIDATION.value)

        # ======================================================================
        # CHECK 8: Strategy Authorization
        # ======================================================================
        if "*" not in self.config.authorized_strategies and proposal.strategy_id not in self.config.authorized_strategies:
            failed_checks.append(RiskCheckName.STRATEGY_AUTHORIZATION.value)
            reasons.append(f"Strategy '{proposal.strategy_id}' is not in authorized strategies registry")
        else:
            passed_checks.append(RiskCheckName.STRATEGY_AUTHORIZATION.value)

        # ======================================================================
        # CHECK 9: Account Solvency & Status Check
        # ======================================================================
        if portfolio.account_status != "ACTIVE":
            failed_checks.append(RiskCheckName.ACCOUNT_SOLVENCY_STATUS.value)
            reasons.append(f"Account is not in ACTIVE status (current: {portfolio.account_status})")
        else:
            # Estimate required margin for this trade (assuming 1.0 / max_leverage initial margin)
            req_margin = (allocated_qty * ref_price) / max(self.config.max_gross_leverage, 1.0)
            if req_margin > portfolio.margin_available:
                failed_checks.append(RiskCheckName.ACCOUNT_SOLVENCY_STATUS.value)
                reasons.append(
                    f"Insufficient available margin: required ${req_margin:,.2f} > available ${portfolio.margin_available:,.2f}"
                )
            else:
                passed_checks.append(RiskCheckName.ACCOUNT_SOLVENCY_STATUS.value)

        # ======================================================================
        # CHECK 10: Trading Session Restrictions
        # ======================================================================
        session_open = proposal.metadata.get("session_open", True)
        if not session_open:
            failed_checks.append(RiskCheckName.TRADING_SESSION_RESTRICTION.value)
            reasons.append(f"Market session for symbol {proposal.symbol} is currently closed")
        else:
            passed_checks.append(RiskCheckName.TRADING_SESSION_RESTRICTION.value)

        # ======================================================================
        # FINAL DECISION SYNTHESIS
        # ======================================================================
        if failed_checks or allocated_qty <= 0.000001:
            decision = RiskDecision.REJECT
            approved_qty = 0.0
        elif adjusted_checks:
            decision = RiskDecision.ADJUST
            approved_qty = round(allocated_qty, 6)
        else:
            decision = RiskDecision.APPROVE
            approved_qty = round(proposal.quantity, 6)

        return self._build_result(
            proposal=proposal,
            decision=decision,
            proposed_qty=proposal.quantity,
            approved_qty=approved_qty,
            ref_price=ref_price,
            passed=passed_checks,
            failed=failed_checks,
            adjusted=adjusted_checks,
            reasons=reasons,
            portfolio=portfolio,
        )

    def _build_result(
        self,
        proposal: TradeProposal,
        decision: RiskDecision,
        proposed_qty: float,
        approved_qty: float,
        ref_price: float,
        passed: List[str],
        failed: List[str],
        adjusted: List[str],
        reasons: List[str],
        portfolio: PortfolioState,
    ) -> RiskEvaluationResult:
        """Construct the immutable RiskEvaluationResult record."""
        return RiskEvaluationResult(
            proposal_id=proposal.proposal_id,
            symbol=proposal.symbol,
            decision=decision,
            proposed_quantity=proposed_qty,
            approved_quantity=approved_qty,
            executed_price_estimate=ref_price,
            passed_checks=list(set(passed)),
            failed_checks=list(set(failed)),
            adjusted_checks=list(set(adjusted)),
            reasons=reasons if reasons else ["All 10 pre-trade risk invariants satisfied"],
            portfolio_metrics={
                "total_equity": portfolio.total_equity,
                "gross_leverage": portfolio.gross_leverage,
                "margin_available": portfolio.margin_available,
                "daily_pnl_pct": portfolio.daily_pnl_pct,
                "total_drawdown_pct": portfolio.peak_to_trough_drawdown_pct,
                "resulting_notional": approved_qty * ref_price,
            },
        )


# Global Singleton Instance
risk_engine = DeterministicRiskEngine()
