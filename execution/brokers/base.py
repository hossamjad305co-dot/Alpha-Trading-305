"""Alpha Trading 305 - Unified Base Broker Adapter Interface.

Defines the normalized broker interface across Forex, Platforms, Multi-Asset, and Crypto brokers.
All broker adapters must conform to this interface.

CRITICAL INVARIANTS:
1. All orders must pass through the Deterministic Pre-Trade Risk Engine.
2. Default environment is always DEMO / PAPER / TESTNET / SANDBOX.
3. Zero withdrawal capabilities exist on any adapter.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from core.schemas.instruments import AssetClass, BrokerEnvironment, Instrument


class BaseBrokerAdapter(ABC):
    """Abstract normalized interface for all broker connectivity adapters."""

    def __init__(
        self,
        broker_name: str,
        asset_class: AssetClass,
        environment: BrokerEnvironment = BrokerEnvironment.DEMO,
        is_mock_fallback: bool = True,
    ):
        self.broker_name = broker_name
        self.asset_class = asset_class
        self.environment = environment
        self.is_mock_fallback = is_mock_fallback
        self.is_authenticated = False

    def get_credentials(self) -> Dict[str, Any]:
        """Dynamically retrieve decrypted credentials from AccountManager for this broker."""
        from core.security.account_manager import get_account_manager
        mgr = get_account_manager()
        creds = mgr.get_active_credentials_for_provider(self.broker_name.lower())
        return creds or {}

    @abstractmethod
    async def authenticate(self) -> bool:
        """Authenticate with broker API using encrypted vault credentials."""
        pass

    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """Check broker connectivity, API latency, and session status."""
        pass

    @abstractmethod
    async def account_status(self) -> Dict[str, Any]:
        """Fetch normalized account status (account_id, currency, status, leverage, equity, margin)."""
        pass

    @abstractmethod
    async def get_balances(self) -> List[Dict[str, Any]]:
        """Fetch list of currency and cash balances."""
        pass

    @abstractmethod
    async def get_positions(self) -> List[Dict[str, Any]]:
        """Fetch active open positions across all instruments."""
        pass

    @abstractmethod
    async def get_open_orders(self) -> List[Dict[str, Any]]:
        """Fetch pending/open limit and stop orders."""
        pass

    @abstractmethod
    async def get_market_data(self, symbol: str) -> Dict[str, Any]:
        """Fetch latest market quote (bid, ask, mid, spread_pips, timestamp)."""
        pass

    @abstractmethod
    async def get_instrument(self, symbol: str) -> Instrument:
        """Fetch canonical normalized instrument specification."""
        pass

    @abstractmethod
    async def submit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        order_type: str = "MARKET",
        price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None,
        client_order_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submit paper/demo order to broker sandbox engine."""
        pass

    @abstractmethod
    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """Cancel an open order by ID."""
        pass

    @abstractmethod
    async def modify_order(
        self,
        order_id: str,
        price: Optional[float] = None,
        quantity: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Modify price, size, or protective stops of an open order."""
        pass

    @abstractmethod
    async def close_position(self, symbol: str, quantity: Optional[float] = None) -> Dict[str, Any]:
        """Close an open position for a given symbol."""
        pass

    @abstractmethod
    async def flatten_all(self) -> Dict[str, Any]:
        """Emergency flatten: Cancel all open orders and close all open positions."""
        pass

    @abstractmethod
    async def reconcile(self) -> Dict[str, Any]:
        """Reconcile local order/position state with broker server truth."""
        pass

    @abstractmethod
    async def get_fills(self, order_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetch trade execution fills and commission records."""
        pass
