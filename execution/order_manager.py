"""Alpha Trading 305 - Pre-Trade Order Manager & Execution Orchestrator.

Enforces the mandatory architectural axiom:
TradeProposal -> Deterministic Risk Engine -> (If APPROVED/ADJUSTED) -> OrderManager -> Broker.
If Risk Engine REJECTS, order execution is strictly blocked from reaching the broker.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional
import uuid
from core.risk.deterministic_engine import DeterministicRiskEngine, risk_engine
from core.risk.kill_switch import kill_switch
from core.schemas.proposals import TradeProposal
from core.schemas.risk import (
    PortfolioState,
    PositionState,
    RiskDecision,
    RiskEvaluationResult,
)
from execution.mock.mock_broker import MockBroker, mock_broker
from execution.state_machine import OrderState, OrderStateMachine

logger = logging.getLogger("alpha.execution.order_manager")


class OrderManager:
    """Orchestrates proposal risk evaluation, order dispatch, and fill reconciliation."""

    def __init__(
        self,
        risk_engine_instance: Optional[DeterministicRiskEngine] = None,
        broker_instance: Optional[MockBroker] = None,
        execution_policy_instance: Optional[Any] = None,
        execution_policy: Optional[Any] = None,
    ):
        from core.execution.execution_policy import get_execution_policy_engine
        self.risk_engine = risk_engine_instance or risk_engine
        self.broker = broker_instance or mock_broker
        self.execution_policy = execution_policy_instance or execution_policy or get_execution_policy_engine()
        self.orders: Dict[str, Dict[str, Any]] = {}
        self.executed_trades_count: int = 0
        self.rejected_proposals_count: int = 0

    def submit_proposal(
        self,
        proposal: TradeProposal,
        portfolio: PortfolioState,
        market_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Process a TradeProposal through the mandatory Deterministic Risk Gate before broker routing.

        Returns:
            Dict containing order summary, risk evaluation result, and execution status.
        """
        client_order_id = f"cl-ord-{uuid.uuid4().hex[:10]}"
        ref_price = market_price or proposal.limit_price or 100.0

        # 1. Evaluate proposal through isolated Deterministic Risk Engine
        risk_eval: RiskEvaluationResult = self.risk_engine.evaluate(
            proposal=proposal,
            portfolio=portfolio,
            market_price=ref_price,
        )

        order_record: Dict[str, Any] = {
            "client_order_id": client_order_id,
            "proposal_id": proposal.proposal_id,
            "strategy_id": proposal.strategy_id,
            "symbol": proposal.symbol,
            "side": proposal.side.value,
            "order_type": proposal.order_type.value,
            "requested_quantity": proposal.quantity,
            "approved_quantity": risk_eval.approved_quantity,
            "risk_decision": risk_eval.decision.value,
            "risk_reasons": risk_eval.reasons,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        # 2. Critical Security Enforcement: Handle Risk Rejection
        if risk_eval.decision == RiskDecision.REJECT or risk_eval.approved_quantity <= 0.0:
            self.rejected_proposals_count += 1
            order_record["status"] = OrderState.RISK_REJECTED.value
            order_record["broker_order_id"] = None
            order_record["executed_fill"] = None
            self.orders[client_order_id] = order_record
            logger.warning(
                f"🛡️ TRADE PROPOSAL REJECTED by Risk Engine: {proposal.symbol} | Reasons: {risk_eval.reasons}"
            )
            # HARD SECURITY AXIOM: Return immediately. Do NOT touch the broker adapter!
            return {
                "success": False,
                "order": order_record,
                "risk_evaluation": risk_eval.model_dump(),
                "message": "Order blocked by Pre-Trade Risk Engine",
            }

        # 3. Execution Policy Enforcement Gate (Velocity, Concurrency, Frequency, Quality)
        exec_policy = self.execution_policy
        policy_decision = exec_policy.evaluate_proposal(proposal, portfolio, market_price=ref_price)
        
        if not policy_decision.allowed:
            self.rejected_proposals_count += 1
            order_record["status"] = "POLICY_BLOCKED"
            order_record["broker_order_id"] = None
            order_record["executed_fill"] = None
            order_record["policy_violations"] = policy_decision.violated_limits
            order_record["policy_reasons"] = policy_decision.reasons
            self.orders[client_order_id] = order_record
            logger.warning(
                f"🛑 TRADE PROPOSAL BLOCKED by Execution Policy: {proposal.symbol} | Reasons: {policy_decision.reasons}"
            )
            return {
                "success": False,
                "order": order_record,
                "risk_evaluation": risk_eval.model_dump(),
                "execution_policy": policy_decision.to_dict(),
                "message": f"Order blocked by Execution Policy: {'; '.join(policy_decision.reasons)}",
            }

        # 4. Handle Approved Orders: Route to Broker
        order_record["status"] = OrderState.RISK_APPROVED.value
        exec_quantity = risk_eval.approved_quantity

        try:
            broker_fill = self.broker.submit_order(
                client_order_id=client_order_id,
                symbol=proposal.symbol,
                side=proposal.side.value,
                order_type=proposal.order_type.value,
                quantity=exec_quantity,
                price=ref_price,
                market_price=ref_price,
            )
            self.executed_trades_count += 1
            exec_policy.record_execution()
            order_record["status"] = OrderState.FILLED.value
            order_record["broker_order_id"] = broker_fill["order_id"]
            order_record["executed_fill"] = broker_fill
            self.orders[client_order_id] = order_record

            # 4. Position & Portfolio State Reconciliation
            self._reconcile_portfolio_position(portfolio, proposal.symbol, proposal.side.value, exec_quantity, broker_fill["avg_fill_price"])

            logger.info(
                f"✅ ORDER EXECUTED via Broker: {proposal.symbol} {proposal.side.value} {exec_quantity} @ {broker_fill['avg_fill_price']}"
            )

            return {
                "success": True,
                "order": order_record,
                "risk_evaluation": risk_eval.model_dump(),
                "message": "Order approved and successfully executed",
            }
        except Exception as e:
            logger.error(f"Error submitting order to broker: {e}")
            order_record["status"] = OrderState.REJECTED_BY_BROKER.value
            order_record["error"] = str(e)
            self.orders[client_order_id] = order_record
            return {
                "success": False,
                "order": order_record,
                "risk_evaluation": risk_eval.model_dump(),
                "message": f"Broker submission failure: {e}",
            }

    def _reconcile_portfolio_position(
        self,
        portfolio: PortfolioState,
        symbol: str,
        side: str,
        quantity: float,
        fill_price: float,
    ) -> None:
        """Update in-memory portfolio positions and cash ledger after fill."""
        cost = quantity * fill_price
        if side.upper() == "BUY":
            portfolio.cash_balance -= cost
            if symbol in portfolio.positions:
                pos = portfolio.positions[symbol]
                total_qty = pos.quantity + quantity
                avg_entry = ((pos.quantity * pos.entry_price) + cost) / max(total_qty, 1e-6)
                pos.quantity = total_qty
                pos.entry_price = avg_entry
                pos.current_price = fill_price
                pos.market_value = total_qty * fill_price
            else:
                portfolio.positions[symbol] = PositionState(
                    symbol=symbol,
                    quantity=quantity,
                    entry_price=fill_price,
                    current_price=fill_price,
                    market_value=cost,
                )
        elif side.upper() == "SELL":
            portfolio.cash_balance += cost
            if symbol in portfolio.positions:
                pos = portfolio.positions[symbol]
                pos.quantity = max(0.0, pos.quantity - quantity)
                pos.current_price = fill_price
                pos.market_value = pos.quantity * fill_price
                if pos.quantity <= 0.0:
                    del portfolio.positions[symbol]

        # Recalculate gross equity
        gross_pos_val = sum(p.market_value for p in portfolio.positions.values())
        portfolio.total_equity = portfolio.cash_balance + gross_pos_val
        portfolio.margin_available = max(0.0, portfolio.cash_balance)

    def reset_for_testing(self) -> None:
        """Reset order manager state for isolated testing."""
        self.orders.clear()
        self.executed_trades_count = 0
        self.rejected_proposals_count = 0


# Global Singleton Order Manager
order_manager = OrderManager()
