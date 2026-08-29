"""Alpha Trading 305 - Deterministic Broker Router.

Guarantees the strict routing invariant:
Resolved Account -> Broker Router -> Specific Execution Adapter.

Hard Rules:
1. Resolves the exact broker adapter for the resolved account's provider and environment.
2. LIVE accounts MUST use LIVE broker adapters.
3. DEMO accounts MUST use DEMO/SANDBOX broker adapters.
4. If broker adapter is unavailable or unsupported: BLOCK EXECUTION.
"""

import logging
from typing import Optional, Tuple
from core.schemas.credentials import AccountResponse
from core.schemas.instruments import BrokerEnvironment
from core.schemas.proposals import TradeProposal
from execution.brokers.base import BaseBrokerAdapter
from execution.brokers.registry import BrokerRegistry

logger = logging.getLogger("alpha.routing.broker")


class BrokerRouter:
    """Deterministic Broker Adapter Router."""

    def __init__(self, broker_registry: Optional[BrokerRegistry] = None):
        self.registry = broker_registry or BrokerRegistry()

    def resolve_adapter(
        self,
        account: AccountResponse,
        proposal: TradeProposal,
    ) -> Tuple[bool, Optional[BaseBrokerAdapter], str]:
        """Resolve the authoritative broker adapter for a resolved trading account."""
        prov_key = account.provider.lower().replace("-", "_")
        acc_env = account.environment.upper()

        target_env = BrokerEnvironment.LIVE if acc_env == "LIVE" else BrokerEnvironment.DEMO

        # 1. Retrieve adapter from registry
        try:
            adapter = self.registry.get_adapter(prov_key, environment=target_env)
        except Exception as e:
            msg = f"Broker router failed: unable to resolve adapter for broker '{prov_key}' ({e})."
            logger.error(f"🚨 BROKER ROUTER VETO: {msg}")
            return False, None, msg

        if not adapter:
            msg = f"Broker router failed: no registered adapter found for broker '{prov_key}'."
            logger.error(f"🚨 BROKER ROUTER VETO: {msg}")
            return False, None, msg

        # 2. Verify Environment Isolation Invariant
        if acc_env == "LIVE" and adapter.environment != BrokerEnvironment.LIVE:
            msg = f"Environment mismatch: account '{account.id}' is LIVE but adapter '{adapter.broker_name}' is in environment '{adapter.environment}'."
            logger.error(f"🚨 BROKER ROUTER VETO: {msg}")
            return False, None, msg

        if acc_env != "LIVE" and adapter.environment == BrokerEnvironment.LIVE:
            msg = f"Environment mismatch: account '{account.id}' is DEMO but adapter '{adapter.broker_name}' is in environment 'LIVE'."
            logger.error(f"🚨 BROKER ROUTER VETO: {msg}")
            return False, None, msg

        return True, adapter, f"Broker adapter '{adapter.broker_name}' ({adapter.environment.value}) resolved successfully."


_broker_router: Optional[BrokerRouter] = None


def get_broker_router() -> BrokerRouter:
    global _broker_router
    if _broker_router is None:
        _broker_router = BrokerRouter()
    return _broker_router
