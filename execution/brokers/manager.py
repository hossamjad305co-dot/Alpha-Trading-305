"""Alpha Trading 305 - Master Broker Manager & Pre-Trade Risk Gate.

Coordinates paper and sandbox broker adapters (Alpaca Paper, Binance Testnet, Mock Broker).
Enforces the fundamental architectural invariant:
TradeProposal -> Deterministic Pre-Trade Risk Engine -> APPROVED -> Paper Broker.
A Risk REJECT results strictly in ZERO broker calls.
"""

import logging
from typing import Any, Dict, Optional
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.schemas.proposals import TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration, RiskDecision
from execution.brokers.alpaca_paper import AlpacaPaperBroker
from execution.brokers.binance_testnet import BinanceTestnetBroker
from execution.mock.mock_broker import MockBroker

logger = logging.getLogger("alpha.broker.manager")


class BrokerManager:
    """Master Broker Manager orchestrating multi-asset paper routing."""

    def __init__(
        self,
        risk_engine: Optional[DeterministicRiskEngine] = None,
    ):
        self.risk_engine = risk_engine or DeterministicRiskEngine(RiskConfiguration())
        self.alpaca_paper = AlpacaPaperBroker()
        self.binance_testnet = BinanceTestnetBroker()
        self.mock_broker = MockBroker()

    async def execute_proposal(
        self,
        proposal: TradeProposal,
        portfolio: PortfolioState,
        market_price: float,
    ) -> Dict[str, Any]:
        """Evaluate pre-trade risk and dispatch to appropriate sandbox broker."""
        # 1. Sole & Final Execution Gate: Deterministic Pre-Trade Risk Engine
        risk_eval = self.risk_engine.evaluate(
            proposal=proposal,
            portfolio=portfolio,
            market_price=market_price,
        )

        # 2. Hard Security Invariant: Halt on Reject
        if risk_eval.decision == RiskDecision.REJECT or risk_eval.approved_quantity <= 0.0:
            logger.warning(f"🛡️ BROKER MANAGER: Proposal {proposal.symbol} REJECTED by Risk Engine: {risk_eval.reasons}")
            return {
                "success": False,
                "status": "RISK_REJECTED",
                "risk_evaluation": risk_eval.model_dump(),
                "broker_response": None,
                "message": "Order blocked by Pre-Trade Risk Engine. Zero broker calls made.",
            }

        # 3. Route to Sandbox Broker Adapter
        exec_qty = risk_eval.approved_quantity
        symbol = proposal.symbol

        if "/" in symbol or "USDT" in symbol or "BTC" in symbol or "ETH" in symbol:
            # Crypto -> Binance Testnet
            broker_resp = await self.binance_testnet.submit_paper_order(
                symbol=symbol,
                side=proposal.side.value,
                quantity=exec_qty,
                order_type=proposal.order_type.value,
                price=market_price,
            )
        else:
            # Equities / ETFs -> Alpaca Paper
            broker_resp = await self.alpaca_paper.submit_paper_order(
                symbol=symbol,
                side=proposal.side.value,
                quantity=exec_qty,
                order_type=proposal.order_type.value,
                limit_price=market_price,
            )

        return {
            "success": True,
            "status": "RISK_APPROVED_AND_EXECUTED",
            "risk_evaluation": risk_eval.model_dump(),
            "broker_response": broker_resp,
            "message": "Order approved by Risk Engine and submitted to paper sandbox.",
        }

    async def get_all_health_statuses(self) -> Dict[str, Any]:
        """Check reachability and environment of all sandbox broker adapters."""
        alpaca_health = await self.alpaca_paper.health_check()
        binance_health = await self.binance_testnet.health_check()
        mock_health = {"status": "CONNECTED", "latency_ms": 0.1, "environment": "INTERNAL_MOCK"}

        return {
            "alpaca_paper": alpaca_health,
            "binance_testnet": binance_health,
            "mock_broker": mock_health,
        }


# Global Singleton Manager
broker_manager = BrokerManager()


def get_broker_manager() -> BrokerManager:
    return broker_manager
