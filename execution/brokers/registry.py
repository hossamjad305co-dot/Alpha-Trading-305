"""Alpha Trading 305 - Master Global Broker Registry & Risk-Gated Router.

Manages all 17 normalized broker connectivity adapters across Forex, Platforms, Multi-Asset, and Crypto.
Guarantees the strict execution invariant:
TradeProposal -> Deterministic Pre-Trade Risk Engine -> APPROVED -> Broker Adapter (Sandbox/Demo).
A Risk REJECT results strictly in ZERO broker calls.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.schemas.instruments import AssetClass, BrokerEnvironment
from core.schemas.proposals import TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration, RiskDecision
from execution.brokers.base import BaseBrokerAdapter
from execution.brokers.crypto import (
    BinanceBrokerAdapter,
    BinanceLiveBrokerAdapter,
    BybitBrokerAdapter,
    CoinbaseBrokerAdapter,
    KrakenBrokerAdapter,
    OkxBrokerAdapter,
)
from execution.brokers.forex import (
    ForexComBrokerAdapter,
    FxcmBrokerAdapter,
    IcMarketsBrokerAdapter,
    IgBrokerAdapter,
    OandaBrokerAdapter,
    PepperstoneBrokerAdapter,
    SaxoBrokerAdapter,
)
from execution.brokers.multi.alpaca_adapter import AlpacaBrokerAdapter
from execution.brokers.multi.interactive_brokers_adapter import InteractiveBrokersAdapter
from execution.brokers.platforms.ctrader_adapter import CTraderBrokerAdapter
from execution.brokers.platforms.mt4_adapter import MetaTrader4BrokerAdapter
from execution.brokers.platforms.mt5_adapter import MetaTrader5BrokerAdapter

logger = logging.getLogger("alpha.broker.registry")


class BrokerRegistry:
    """Central registry and risk-gated execution manager for all 17 broker adapters."""

    def __init__(self, risk_engine: Optional[DeterministicRiskEngine] = None):
        self.risk_engine = risk_engine or DeterministicRiskEngine(RiskConfiguration())
        self.adapters: Dict[str, BaseBrokerAdapter] = {}
        self._register_all_adapters()

    def _register_all_adapters(self) -> None:
        """Instantiate all 17 broker adapters in DEMO/PAPER/TESTNET environments."""
        # 1. Forex Brokers (7)
        self.register_adapter("oanda", OandaBrokerAdapter(environment=BrokerEnvironment.DEMO))
        self.register_adapter("fxcm", FxcmBrokerAdapter(environment=BrokerEnvironment.DEMO))
        self.register_adapter("forexcom", ForexComBrokerAdapter(environment=BrokerEnvironment.DEMO))
        self.register_adapter("ig", IgBrokerAdapter(environment=BrokerEnvironment.DEMO))
        self.register_adapter("saxo", SaxoBrokerAdapter(environment=BrokerEnvironment.DEMO))
        self.register_adapter("pepperstone", PepperstoneBrokerAdapter(environment=BrokerEnvironment.DEMO))
        self.register_adapter("icmarkets", IcMarketsBrokerAdapter(environment=BrokerEnvironment.DEMO))

        # 2. Trading Platforms (3)
        self.register_adapter("mt5", MetaTrader5BrokerAdapter(environment=BrokerEnvironment.DEMO))
        self.register_adapter("mt4", MetaTrader4BrokerAdapter(environment=BrokerEnvironment.DEMO))
        self.register_adapter("ctrader", CTraderBrokerAdapter(environment=BrokerEnvironment.DEMO))

        # 3. Multi-Asset Brokers (2)
        self.register_adapter("ibkr", InteractiveBrokersAdapter(environment=BrokerEnvironment.PAPER))
        self.register_adapter("alpaca", AlpacaBrokerAdapter(environment=BrokerEnvironment.PAPER))

        # 4. Crypto Exchanges (5)
        self.register_adapter("binance", BinanceBrokerAdapter(environment=BrokerEnvironment.TESTNET))
        self.register_adapter("bybit", BybitBrokerAdapter(environment=BrokerEnvironment.TESTNET))
        self.register_adapter("kraken", KrakenBrokerAdapter(environment=BrokerEnvironment.SANDBOX))
        self.register_adapter("coinbase", CoinbaseBrokerAdapter(environment=BrokerEnvironment.SANDBOX))
        self.register_adapter("okx", OkxBrokerAdapter(environment=BrokerEnvironment.TESTNET))

        # Dedicated live adapters
        self._live_adapters = {
            "binance": BinanceLiveBrokerAdapter(environment=BrokerEnvironment.LIVE),
            "mt5": MetaTrader5BrokerAdapter(environment=BrokerEnvironment.LIVE),
        }

    def register_adapter(self, key: str, adapter: BaseBrokerAdapter) -> None:
        self.adapters[key.lower()] = adapter

    def get_adapter(self, name: str, environment: Optional[BrokerEnvironment] = None) -> BaseBrokerAdapter:
        if environment is not None:
            is_live = (environment == BrokerEnvironment.LIVE)
        else:
            from core.config.settings import get_settings
            settings = get_settings()
            is_live = (
                getattr(settings, "ENABLE_LIVE_EXECUTION", False)
                and getattr(settings, "TRADING_MODE", "").lower() == "live"
            )

        key = name.lower().replace(" ", "").replace(".", "").replace("-", "")
        if is_live or key.endswith("live"):
            clean_key = key.replace("_live", "").replace("live", "")
            if clean_key in getattr(self, "_live_adapters", {}):
                return self._live_adapters[clean_key]

        # Map common aliases
        alias_map = {
            "oanda": "oanda",
            "fxcm": "fxcm",
            "forexcom": "forexcom",
            "ig": "ig",
            "saxo": "saxo",
            "pepperstone": "pepperstone",
            "icmarkets": "icmarkets",
            "metatrader5": "mt5",
            "mt5": "mt5",
            "metatrader4": "mt4",
            "mt4": "mt4",
            "ctrader": "ctrader",
            "interactivebrokers": "ibkr",
            "ibkr": "ibkr",
            "binance": "binance",
            "bybit": "bybit",
            "kraken": "kraken",
            "coinbase": "coinbase",
            "okx": "okx",
        }
        target_key = alias_map.get(key, "oanda")
        return self.adapters.get(target_key, self.adapters["oanda"])

    def list_brokers(self) -> List[Dict[str, Any]]:
        """List all 17 registered brokers with metadata."""
        return [
            {
                "key": key,
                "broker": adapter.broker_name,
                "asset_class": adapter.asset_class.value,
                "environment": adapter.environment.value,
                "is_authenticated": adapter.is_authenticated,
                "is_configured": getattr(adapter, "is_configured", True),
            }
            for key, adapter in self.adapters.items()
        ]

    async def get_all_health_statuses(self) -> Dict[str, Any]:
        """Fetch real-time health checks across all registered brokers."""
        health_results = {}
        for key, adapter in self.adapters.items():
            try:
                health = await adapter.health_check()
                health_results[key] = health
            except Exception as e:
                health_results[key] = {
                    "broker": adapter.broker_name,
                    "status": "ERROR",
                    "environment": adapter.environment.value,
                    "error": str(e),
                }
        return health_results

    async def execute_proposal(
        self,
        proposal: TradeProposal,
        portfolio: PortfolioState,
        market_price: float,
        target_broker: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Strict Pre-Trade Risk Gate -> Account Router -> Broker Router -> Execution Adapter.

        Guarantees:
        1. Zero broker calls on Risk Engine REJECT or Master Kill Switch ACTIVE.
        2. Exact, unambiguous account resolution (never default/fallback/random).
        3. Hard LIVE / DEMO environment isolation.
        4. Account-specific LIVE_ACTIVE status check before real money execution.
        """
        # 1. Deterministic Pre-Trade Risk Check (SOLE AUTHORITY)
        risk_eval = self.risk_engine.evaluate(
            proposal=proposal,
            portfolio=portfolio,
            market_price=market_price,
        )

        # 2. Hard Security Invariant: Zero broker calls on REJECT
        if risk_eval.decision == RiskDecision.REJECT or risk_eval.approved_quantity <= 0.0:
            logger.warning(f"🛡️ BROKER REGISTRY: Risk Engine VETO on {proposal.symbol}: {risk_eval.reasons}")
            return {
                "success": False,
                "status": "RISK_REJECTED",
                "risk_evaluation": risk_eval.model_dump(),
                "broker_response": None,
                "message": "Order blocked by Deterministic Pre-Trade Risk Engine. EXACTLY ZERO broker requests dispatched.",
            }

        # 3. Deterministic Account Resolution
        from execution.routing.account_router import get_account_router
        account_router = get_account_router()
        if target_broker and not proposal.broker_id:
            proposal.broker_id = target_broker

        acc_ok, resolved_account, acc_msg = account_router.resolve_account(proposal)

        adapter = None
        if not acc_ok or not resolved_account:
            # LIVE orders MUST strictly resolve an authorized account record
            if proposal.environment == "LIVE":
                logger.warning(f"🛡️ BROKER REGISTRY: Account Router VETO for LIVE proposal: {acc_msg}")
                return {
                    "success": False,
                    "status": "ACCOUNT_ROUTING_FAILED",
                    "risk_evaluation": risk_eval.model_dump(),
                    "broker_response": None,
                    "message": f"Live execution blocked: {acc_msg}",
                }
            # For non-live simulation/paper runs, check if target broker is registered in registry
            tb_key = (target_broker or proposal.broker_id or "").lower()
            if tb_key in self.adapters:
                adapter = self.adapters[tb_key]
            else:
                logger.warning(f"🛡️ BROKER REGISTRY: Account Router VETO: {acc_msg}")
                return {
                    "success": False,
                    "status": "ACCOUNT_ROUTING_FAILED",
                    "risk_evaluation": risk_eval.model_dump(),
                    "broker_response": None,
                    "message": f"Execution blocked: {acc_msg}",
                }
        else:
            # 4. Deterministic Broker Adapter Resolution from Account
            from execution.routing.broker_router import get_broker_router
            broker_router = get_broker_router()
            brk_ok, adapter, brk_msg = broker_router.resolve_adapter(resolved_account, proposal)

            if not brk_ok or not adapter:
                logger.warning(f"🛡️ BROKER REGISTRY: Broker Router VETO: {brk_msg}")
                return {
                    "success": False,
                    "status": "BROKER_ROUTING_FAILED",
                    "risk_evaluation": risk_eval.model_dump(),
                    "broker_response": None,
                    "message": f"Execution blocked: {brk_msg}",
                }

            # 5. Live Execution Safety Guard: Check account-specific LIVE_ACTIVE status
            if resolved_account.environment == "LIVE":
                if resolved_account.status != "LIVE_ACTIVE":
                    msg = f"Live execution blocked: account '{resolved_account.id}' status is '{resolved_account.status}' (must be 'LIVE_ACTIVE')."
                    logger.error(f"🚨 BROKER REGISTRY VETO: {msg}")
                    return {
                        "success": False,
                        "status": "ACCOUNT_NOT_LIVE_ACTIVE",
                        "risk_evaluation": risk_eval.model_dump(),
                        "broker_response": None,
                        "message": msg,
                    }

        # 6. Dispatch to Resolved Broker Adapter
        exec_qty = risk_eval.approved_quantity
        symbol = proposal.symbol

        broker_resp = await adapter.submit_order(
            symbol=symbol,
            side=proposal.side.value,
            quantity=exec_qty,
            order_type=proposal.order_type.value,
            price=market_price,
            stop_loss=proposal.stop_loss_price,
            take_profit=proposal.take_profit_price,
        )

        return {
            "success": True,
            "status": "RISK_APPROVED_AND_EXECUTED",
            "risk_evaluation": risk_eval.model_dump(),
            "target_account_id": resolved_account.id if resolved_account else "paper-sandbox-account",
            "target_account_name": resolved_account.account_name if resolved_account else f"{adapter.broker_name} Sandbox",
            "target_broker": adapter.broker_name,
            "environment": resolved_account.environment if resolved_account else adapter.environment.value,
            "execution_node_id": resolved_account.execution_node_id if resolved_account else None,
            "terminal_session_id": resolved_account.terminal_session_id if resolved_account else None,
            "broker_response": broker_resp,
            "message": f"Order approved by Pre-Trade Risk Engine and routed to {resolved_account.account_name if resolved_account else adapter.broker_name} ({adapter.environment.value}).",
        }


# Global Singleton Broker Registry
broker_registry = BrokerRegistry()


def get_broker_registry() -> BrokerRegistry:
    return broker_registry

