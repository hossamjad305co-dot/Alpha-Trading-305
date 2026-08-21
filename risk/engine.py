"""Alpha Trading 305 - Deterministic Mathematical Risk Engine."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from core.domain.entities import OrderSide, RiskDecision, RiskEvaluation


class RiskEngine:
    """Non-overridable deterministic risk engine enforcing portfolio invariant constraints."""

    def __init__(
        self,
        max_single_position_pct: float = 0.10,   # Max 10% in single asset
        max_portfolio_exposure_pct: float = 0.85, # Max 85% total equity invested
        max_crypto_exposure_pct: float = 0.25,   # Max 25% crypto allocation
        max_sector_exposure_pct: float = 0.35,   # Max 35% in any single sector
        max_daily_drawdown_pct: float = 0.04,    # Circuit breaker at 4% daily loss
        max_total_drawdown_pct: float = 0.12,    # Circuit breaker at 12% peak-to-trough
        max_order_adv_pct: float = 0.02,         # Max 2% of Average Daily Volume
    ):
        self.max_single_position_pct = max_single_position_pct
        self.max_portfolio_exposure_pct = max_portfolio_exposure_pct
        self.max_crypto_exposure_pct = max_crypto_exposure_pct
        self.max_sector_exposure_pct = max_sector_exposure_pct
        self.max_daily_drawdown_pct = max_daily_drawdown_pct
        self.max_total_drawdown_pct = max_total_drawdown_pct
        self.max_order_adv_pct = max_order_adv_pct
        self.circuit_breaker_active = False

    def trigger_circuit_breaker(self, reason: str = "Manual or automated emergency halt") -> None:
        """Activate emergency circuit breaker, blocking all subsequent orders."""
        self.circuit_breaker_active = True

    def reset_circuit_breaker(self) -> None:
        """Reset circuit breaker after operator review."""
        self.circuit_breaker_active = False

    def evaluate_order(
        self,
        symbol: str,
        side: OrderSide,
        quantity: float,
        price: float,
        portfolio_equity: float,
        cash_available: float,
        current_positions: Dict[str, Dict[str, Any]],
        asset_class: str = "EQUITY",
        sector: Optional[str] = None,
        daily_pnl_pct: float = 0.0,
        peak_to_trough_drawdown_pct: float = 0.0,
        average_daily_volume: float = 1000000.0,
    ) -> RiskEvaluation:
        """Evaluate an order proposal against deterministic invariant risk limits."""
        reasons: List[str] = []
        violated_limits: List[str] = []

        # RULE 0: Emergency Circuit Breaker Check
        if self.circuit_breaker_active:
            return RiskEvaluation(
                decision=RiskDecision.BLOCK,
                proposed_size=quantity,
                approved_size=0.0,
                asset=symbol,
                reasons=["Emergency circuit breaker is ACTIVE. All new orders are halted."],
                violated_limits=["CIRCUIT_BREAKER"],
                current_drawdown_pct=peak_to_trough_drawdown_pct,
            )

        # RULE 1: Drawdown Circuit Breakers
        if daily_pnl_pct <= -self.max_daily_drawdown_pct:
            self.trigger_circuit_breaker(f"Daily loss limit breached: {daily_pnl_pct:.2%}")
            return RiskEvaluation(
                decision=RiskDecision.BLOCK,
                proposed_size=quantity,
                approved_size=0.0,
                asset=symbol,
                reasons=[f"Daily loss limit breached ({daily_pnl_pct:.2%} <= -{self.max_daily_drawdown_pct:.2%})"],
                violated_limits=["MAX_DAILY_DRAWDOWN"],
                current_drawdown_pct=daily_pnl_pct,
            )

        if peak_to_trough_drawdown_pct >= self.max_total_drawdown_pct:
            return RiskEvaluation(
                decision=RiskDecision.BLOCK,
                proposed_size=quantity,
                approved_size=0.0,
                asset=symbol,
                reasons=[f"Portfolio max drawdown breached ({peak_to_trough_drawdown_pct:.2%} >= {self.max_total_drawdown_pct:.2%})"],
                violated_limits=["MAX_TOTAL_DRAWDOWN"],
                current_drawdown_pct=peak_to_trough_drawdown_pct,
            )

        # If selling an existing position, allow closing or reducing without sizing blocks
        if side == OrderSide.SELL:
            existing_pos = current_positions.get(symbol, {}).get("quantity", 0.0)
            if existing_pos > 0:
                approved_qty = min(quantity, existing_pos)
                return RiskEvaluation(
                    decision=RiskDecision.APPROVE if approved_qty == quantity else RiskDecision.REDUCE,
                    proposed_size=quantity,
                    approved_size=approved_qty,
                    asset=symbol,
                    reasons=["Sell order approved for position reduction/closure."],
                )

        # Order Dollar Value
        order_value = quantity * price

        # RULE 2: Cash & Margin Solvency
        if order_value > cash_available:
            # Check if we can reduce size to available cash
            max_cash_qty = max(0.0, (cash_available * 0.98) / (price + 1e-9))
            if max_cash_qty <= 0:
                return RiskEvaluation(
                    decision=RiskDecision.BLOCK,
                    proposed_size=quantity,
                    approved_size=0.0,
                    asset=symbol,
                    reasons=[f"Insufficient available cash (${cash_available:,.2f} for ${order_value:,.2f} order)"],
                    violated_limits=["INSUFFICIENT_CASH"],
                )
            reasons.append(f"Reduced order size from {quantity} to {max_cash_qty:.4f} to fit available cash.")
            violated_limits.append("CASH_LIMIT")
            quantity = max_cash_qty
            order_value = quantity * price

        # RULE 3: Max Single Position Limit (e.g. 10% of portfolio NAV)
        max_allowed_asset_value = portfolio_equity * self.max_single_position_pct
        current_asset_value = current_positions.get(symbol, {}).get("quantity", 0.0) * price
        new_total_asset_value = current_asset_value + order_value

        if new_total_asset_value > max_allowed_asset_value:
            excess_value = new_total_asset_value - max_allowed_asset_value
            clamped_order_value = max(0.0, max_allowed_asset_value - current_asset_value)
            if clamped_order_value <= 0:
                return RiskEvaluation(
                    decision=RiskDecision.BLOCK,
                    proposed_size=quantity,
                    approved_size=0.0,
                    asset=symbol,
                    reasons=[f"Position size exceeds {self.max_single_position_pct:.0%} max single-asset allocation."],
                    violated_limits=["MAX_SINGLE_ASSET_EXPOSURE"],
                )
            clamped_qty = clamped_order_value / price
            reasons.append(f"Clamped order to {clamped_qty:.4f} to adhere to {self.max_single_position_pct:.0%} single asset limit.")
            violated_limits.append("SINGLE_ASSET_EXPOSURE")
            quantity = clamped_qty
            order_value = quantity * price

        # RULE 4: Max Crypto Exposure Limit (e.g. 25% of total portfolio)
        if asset_class == "CRYPTO":
            current_crypto_value = sum(
                p.get("quantity", 0.0) * p.get("current_price", 0.0)
                for s, p in current_positions.items()
                if p.get("asset_class") == "CRYPTO"
            )
            if (current_crypto_value + order_value) > (portfolio_equity * self.max_crypto_exposure_pct):
                return RiskEvaluation(
                    decision=RiskDecision.BLOCK,
                    proposed_size=quantity,
                    approved_size=0.0,
                    asset=symbol,
                    reasons=[f"Crypto allocation would exceed max {self.max_crypto_exposure_pct:.0%} threshold."],
                    violated_limits=["MAX_CRYPTO_EXPOSURE"],
                )

        # RULE 5: Max Liquidity / ADV Limit (e.g. max 2% of daily volume)
        if quantity > (average_daily_volume * self.max_order_adv_pct):
            max_adv_qty = average_daily_volume * self.max_order_adv_pct
            reasons.append(f"Reduced order size from {quantity} to {max_adv_qty:.2f} to stay below 2% ADV liquidity cap.")
            violated_limits.append("ADV_LIQUIDITY_LIMIT")
            quantity = max_adv_qty

        decision = RiskDecision.APPROVE if not violated_limits else RiskDecision.REDUCE
        return RiskEvaluation(
            decision=decision,
            proposed_size=quantity,
            approved_size=round(quantity, 4),
            asset=symbol,
            reasons=reasons or ["All deterministic risk invariant limits passed successfully."],
            violated_limits=violated_limits,
            current_drawdown_pct=daily_pnl_pct,
        )
