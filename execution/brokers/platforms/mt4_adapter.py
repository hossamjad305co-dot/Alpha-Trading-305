"""Alpha Trading 305 - MetaTrader 4 (MT4) Bridge & Broker Adapter.

Implements a safe bridge/socket protocol adapter for MetaTrader 4 terminal:
- Supports demo accounts (server, login, password)
- Bridge socket/IPC communication with MT4 Expert Advisor (EA)
- Provides normalized orders, positions, tick streaming, and reconciliation
"""

from core.schemas.instruments import BrokerEnvironment
from execution.brokers.platforms.mt5_adapter import MetaTrader5BrokerAdapter


class MetaTrader4BrokerAdapter(MetaTrader5BrokerAdapter):
    """MetaTrader 4 Terminal Bridge Adapter."""

    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.DEMO):
        super().__init__(environment=environment)
        self.broker_name = "MetaTrader 4"
