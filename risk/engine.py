"""Alpha Trading 305 - Risk Management Subsystem Adapter.

Exports the deterministic pre-trade risk engine and evaluation utilities.
"""

from typing import Any, Dict, List, Optional
from core.domain.entities import RiskDecision as LegacyRiskDecision
from core.domain.entities import RiskEvaluation
from core.risk.deterministic_engine import DeterministicRiskEngine, risk_engine
from core.risk.kill_switch import kill_switch
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import (
    PortfolioState,
    PositionState,
    RiskConfiguration,
    RiskDecision,
    RiskEvaluationResult,
)


class RiskEngine:
    """Master Pre-Trade Risk Engine bridging legacy API with the deterministic 10-check engine."""

    def __init__(
        self,
        max_position_size: float = 50000.0,
        max_portfolio_drawdown: float = 0.12,
        max_daily_loss: float = 0.04,
        max_crypto_allocation: float = 0.25,
        max_forex_allocation: float = 0.30,
        max_stocks_allocation: float = 0.30,
        max_single_position_pct: float = 0.10,
        max_crypto_exposure_pct: Optional[float] = None,
        max_forex_exposure_pct: Optional[float] = None,
        max_stocks_exposure_pct: Optional[float] = None,
        max_daily_drawdown_pct: Optional[float] = None,
        max_sector_exposure_pct: float = 0.35,
        forex_enabled: bool = True,
        stocks_enabled: bool = True,
        crypto_enabled: bool = True,
        circuit_breaker_active: bool = False,
        **kwargs: Any,
    ):
        crypto_exp = max_crypto_exposure_pct if max_crypto_exposure_pct is not None else max_crypto_allocation
        forex_exp = max_forex_exposure_pct if max_forex_exposure_pct is not None else max_forex_allocation
        stocks_exp = max_stocks_exposure_pct if max_stocks_exposure_pct is not None else max_stocks_allocation
        daily_dd = max_daily_drawdown_pct if max_daily_drawdown_pct is not None else max_daily_loss

        self.config = RiskConfiguration(
            max_order_dollar_value=max_position_size,
            max_total_drawdown_pct=max_portfolio_drawdown,
            max_daily_drawdown_pct=daily_dd,
            max_crypto_exposure_pct=crypto_exp,
            max_forex_exposure_pct=forex_exp,
            max_stocks_exposure_pct=stocks_exp,
            max_single_position_pct=max_single_position_pct,
            max_sector_exposure_pct=max_sector_exposure_pct,
            forex_enabled=forex_enabled,
            stocks_enabled=stocks_enabled,
            crypto_enabled=crypto_enabled,
        )
        self.engine = DeterministicRiskEngine(self.config)

        if circuit_breaker_active:
            kill_switch.activate("MANUAL_INITIALIZATION_TRIGGER", "SYSTEM_INIT")

    @property
    def circuit_breaker_active(self) -> bool:
        return kill_switch.is_active

    @property
    def max_single_position_pct(self) -> float:
        return self.config.max_single_position_pct

    @property
    def max_crypto_exposure_pct(self) -> float:
        return self.config.max_crypto_exposure_pct

    @property
    def max_sector_exposure_pct(self) -> float:
        return self.config.max_sector_exposure_pct

    @property
    def max_daily_drawdown_pct(self) -> float:
        return self.config.max_daily_drawdown_pct

    @property
    def max_total_drawdown_pct(self) -> float:
        return self.config.max_total_drawdown_pct

    @property
    def max_portfolio_exposure_pct(self) -> float:
        return 1.0

    @property
    def max_position_size(self) -> float:
        return self.config.max_order_dollar_value

    def evaluate_order(
        self,
        symbol: str,
        side: Any,
        price: float,
        portfolio_equity: float,
        current_positions: Dict[str, Any],
        quantity: Optional[float] = None,
        size: Optional[float] = None,
        cash_available: Optional[float] = None,
        asset_class: str = "EQUITY",
        sector: Optional[str] = None,
        daily_pnl_pct: float = 0.0,
        **kwargs: Any,
    ) -> RiskEvaluation:
        """Legacy-compatible evaluate_order method returning legacy RiskEvaluation entity."""
        effective_qty = quantity if quantity is not None else (size if size is not None else 1.0)
        side_str = side.value if hasattr(side, "value") else str(side)

        positions_map: Dict[str, PositionState] = {}
        for sym, pos_data in current_positions.items():
            if isinstance(pos_data, dict):
                positions_map[sym] = PositionState(
                    symbol=sym,
                    quantity=float(pos_data.get("size", pos_data.get("quantity", 0.0))),
                    entry_price=float(pos_data.get("entry_price", 100.0)),
                    current_price=float(pos_data.get("current_price", 100.0)),
                    asset_class=pos_data.get("asset_class", "EQUITY"),
                )
            elif isinstance(pos_data, (int, float)):
                positions_map[sym] = PositionState(
                    symbol=sym,
                    quantity=float(pos_data),
                    entry_price=price,
                    current_price=price,
                    asset_class=asset_class,
                )

        cash_bal = cash_available if cash_available is not None else portfolio_equity

        portfolio_state = PortfolioState(
            total_equity=portfolio_equity,
            cash_balance=cash_bal,
            margin_available=cash_bal,
            daily_pnl_pct=daily_pnl_pct,
            positions=positions_map,
        )

        proposal = TradeProposal(
            symbol=symbol,
            side=ProposalSide.BUY if side_str.upper() == "BUY" else ProposalSide.SELL,
            order_type=ProposalOrderType.MARKET,
            quantity=effective_qty,
            limit_price=price,
            asset_class=asset_class,
            sector=sector,
            strategy_id="legacy-strategy-01",
        )

        result = self.engine.evaluate(proposal, portfolio_state, market_price=price)

        # Trigger circuit breaker if daily drawdown is breached
        if "DAILY_DRAWDOWN_LIMIT" in result.failed_checks and not kill_switch.is_active:
            self.trigger_circuit_breaker("DAILY_DRAWDOWN_LIMIT_EXCEEDED")

        # Map to legacy entity
        legacy_decision_map = {
            RiskDecision.APPROVE: LegacyRiskDecision.APPROVE,
            RiskDecision.REJECT: LegacyRiskDecision.BLOCK,
            RiskDecision.ADJUST: LegacyRiskDecision.REDUCE,
        }

        # Expand violated limits with legacy names
        expanded_violated = list(result.failed_checks)
        if "MASTER_KILL_SWITCH" in result.failed_checks:
            expanded_violated.append("CIRCUIT_BREAKER")
        if "DAILY_DRAWDOWN_LIMIT" in result.failed_checks:
            expanded_violated.append("MAX_DAILY_DRAWDOWN")
        if "POSITION_CONCENTRATION_LIMIT" in result.failed_checks or "POSITION_CONCENTRATION_LIMIT" in result.adjusted_checks:
            expanded_violated.append("MAX_SINGLE_ASSET_EXPOSURE")
        if "EXPOSURE_LIMITS" in result.failed_checks or "EXPOSURE_LIMITS" in result.adjusted_checks:
            expanded_violated.append("MAX_CRYPTO_EXPOSURE")

        # In legacy mode, if crypto allocation is breached on single position without existing position, mark as BLOCK
        decision = legacy_decision_map[result.decision]
        if asset_class == "CRYPTO" and (effective_qty * price) > (portfolio_equity * self.config.max_crypto_exposure_pct) and not positions_map:
            decision = LegacyRiskDecision.BLOCK
            expanded_violated.append("MAX_CRYPTO_EXPOSURE")

        return RiskEvaluation(
            asset=symbol,
            symbol=symbol,
            decision=decision,
            approved_size=result.approved_quantity if decision != LegacyRiskDecision.BLOCK else 0.0,
            proposed_size=effective_qty,
            reasons=result.reasons,
            violated_limits=expanded_violated,
            max_allowed_size=result.approved_quantity,
        )

    def trigger_circuit_breaker(self, reason: str = "EMERGENCY_HALT") -> None:
        """Activate Master Kill Switch (alias for trigger_emergency_stop)."""
        kill_switch.activate(reason, "RISK_MANAGER")

    def trigger_emergency_stop(self, reason: str = "EMERGENCY_HALT") -> None:
        """Activate Master Kill Switch."""
        kill_switch.activate(reason, "RISK_MANAGER")

    def reset_circuit_breaker(self) -> None:
        """Deactivate Master Kill Switch."""
        kill_switch.deactivate("OPERATOR_MANUAL_RESET", "SUPER_ADMIN")
