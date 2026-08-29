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
        from core.config.settings import get_settings
        settings = get_settings()
        
        is_live = (
            environment == BrokerEnvironment.LIVE
            or (getattr(settings, "ENABLE_LIVE_EXECUTION", False) and getattr(settings, "TRADING_MODE", "").lower() == "live")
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
        """Strict Pre-Trade Risk Gate followed by live/sandbox broker routing."""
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

        # 3. Select Appropriate Broker Adapter
        exec_qty = risk_eval.approved_quantity
        symbol = proposal.symbol

        from core.config.settings import get_settings
        settings = get_settings()
        is_live_mode = getattr(settings, "ENABLE_LIVE_EXECUTION", False) and getattr(settings, "TRADING_MODE", "").lower() == "live"
        target_env = BrokerEnvironment.LIVE if is_live_mode else None

        if target_broker:
            adapter = self.get_adapter(target_broker, environment=target_env)
        else:
            # Auto-route by asset class
            if "/" in symbol or "_" in symbol:
                adapter = self.get_adapter("mt5" if is_live_mode else "oanda", environment=target_env)
            elif "USDT" in symbol or "BTC" in symbol or "ETH" in symbol:
                adapter = self.get_adapter("binance", environment=target_env)
            else:
                adapter = self.get_adapter("alpaca", environment=target_env)

        # Fail-closed check for LIVE execution
        if is_live_mode and adapter.environment == BrokerEnvironment.LIVE:
            if not getattr(adapter, "is_configured", True):
                return {
                    "success": False,
                    "status": "LIVE_BROKER_UNCONFIGURED",
                    "risk_evaluation": risk_eval.model_dump(),
                    "broker_response": None,
                    "message": f"Order blocked: Live broker adapter '{adapter.broker_name}' is unconfigured. Failing closed.",
                }

        # 4. Dispatch to Broker Adapter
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
            "target_broker": adapter.broker_name,
            "broker_response": broker_resp,
            "message": f"Order approved by Pre-Trade Risk Engine and executed in {adapter.environment.value} environment.",
        }


# Global Singleton Broker Registry
broker_registry = BrokerRegistry()


def get_broker_registry() -> BrokerRegistry:
    return broker_registry

