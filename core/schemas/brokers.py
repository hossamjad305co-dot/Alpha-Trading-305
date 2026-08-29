"""Alpha Trading 305 - Canonical Broker Entity & Capabilities Schema.

Defines:
- Canonical BrokerEntity schema
- BrokerType (CRYPTO, PLATFORM, FOREX, MULTI_ASSET)
- Supported environments & trading capabilities
- Global broker catalogue
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class BrokerType(str, Enum):
    CRYPTO = "CRYPTO"
    PLATFORM = "PLATFORM"
    FOREX = "FOREX"
    MULTI_ASSET = "MULTI_ASSET"


class BrokerCapability(str, Enum):
    SPOT = "SPOT"
    MARGIN = "MARGIN"
    FUTURES = "FUTURES"
    FOREX = "FOREX"
    CFD = "CFD"
    EQUITIES = "EQUITIES"
    OPTIONS = "OPTIONS"
    OCO = "OCO"
    BRACKET = "BRACKET"
    TRAILING_STOP = "TRAILING_STOP"
    MULTI_ACCOUNT = "MULTI_ACCOUNT"


class BrokerEntity(BaseModel):
    """Canonical Broker Entity Model."""
    broker_id: str = Field(..., description="Unique broker identifier (e.g. BINANCE, MT5, OANDA, IBKR, ALPACA)")
    broker_type: BrokerType = Field(..., description="Broker classification")
    display_name: str = Field(..., description="Human-readable broker name")
    description: str = Field(default="", description="Broker summary")
    supported_environments: List[str] = Field(default_factory=lambda: ["DEMO", "SANDBOX", "LIVE"])
    capabilities: List[str] = Field(default_factory=list)
    status: str = Field(default="ACTIVE", description="ACTIVE | STANDBY | DISABLED")
    execution_node_required: bool = Field(default=False, description="Whether execution requires an external execution node (e.g. MT5-WIN-001)")
    default_server: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


# ==============================================================================
# CANONICAL BROKER CATALOGUE (17 Supported Brokers & Platforms)
# ==============================================================================

CANONICAL_BROKERS: Dict[str, BrokerEntity] = {
    # --- Platforms ---
    "MT5": BrokerEntity(
        broker_id="MT5",
        broker_type=BrokerType.PLATFORM,
        display_name="MetaTrader 5",
        description="Institutional MetaTrader 5 multi-asset terminal execution via secure Windows Node bridge",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD", "FUTURES", "EQUITIES", "BRACKET", "MULTI_ACCOUNT"],
        status="ACTIVE",
        execution_node_required=True,
    ),
    "MT4": BrokerEntity(
        broker_id="MT4",
        broker_type=BrokerType.PLATFORM,
        display_name="MetaTrader 4",
        description="MetaTrader 4 desktop terminal execution",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD"],
        status="STANDBY",
        execution_node_required=True,
    ),
    "CTRADER": BrokerEntity(
        broker_id="CTRADER",
        broker_type=BrokerType.PLATFORM,
        display_name="cTrader Open API",
        description="Spotware cTrader Open API direct execution",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD", "BRACKET"],
        status="ACTIVE",
        execution_node_required=False,
    ),

    # --- Crypto Exchanges ---
    "BINANCE": BrokerEntity(
        broker_id="BINANCE",
        broker_type=BrokerType.CRYPTO,
        display_name="Binance",
        description="Binance Global Spot and USDT-M Futures execution",
        supported_environments=["TESTNET", "SANDBOX", "LIVE"],
        capabilities=["SPOT", "MARGIN", "FUTURES", "OCO"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "BYBIT": BrokerEntity(
        broker_id="BYBIT",
        broker_type=BrokerType.CRYPTO,
        display_name="Bybit",
        description="Bybit Derivatives and Unified Trading Account",
        supported_environments=["TESTNET", "LIVE"],
        capabilities=["SPOT", "FUTURES", "BRACKET"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "KRAKEN": BrokerEntity(
        broker_id="KRAKEN",
        broker_type=BrokerType.CRYPTO,
        display_name="Kraken",
        description="Kraken Spot and Margin exchange",
        supported_environments=["SANDBOX", "LIVE"],
        capabilities=["SPOT", "MARGIN"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "COINBASE": BrokerEntity(
        broker_id="COINBASE",
        broker_type=BrokerType.CRYPTO,
        display_name="Coinbase Advanced",
        description="Coinbase Advanced Trading API",
        supported_environments=["SANDBOX", "LIVE"],
        capabilities=["SPOT"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "OKX": BrokerEntity(
        broker_id="OKX",
        broker_type=BrokerType.CRYPTO,
        display_name="OKX",
        description="OKX Spot, Margin, and Perpetual Swaps",
        supported_environments=["TESTNET", "LIVE"],
        capabilities=["SPOT", "MARGIN", "FUTURES"],
        status="ACTIVE",
        execution_node_required=False,
    ),

    # --- Forex Brokers ---
    "OANDA": BrokerEntity(
        broker_id="OANDA",
        broker_type=BrokerType.FOREX,
        display_name="OANDA v20",
        description="OANDA v20 REST API execution",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD", "BRACKET", "TRAILING_STOP"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "FXCM": BrokerEntity(
        broker_id="FXCM",
        broker_type=BrokerType.FOREX,
        display_name="FXCM ForexConnect",
        description="FXCM REST & FIX API",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "FOREXCOM": BrokerEntity(
        broker_id="FOREXCOM",
        broker_type=BrokerType.FOREX,
        display_name="FOREX.com",
        description="Gain Capital / FOREX.com Trading API",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "IG": BrokerEntity(
        broker_id="IG",
        broker_type=BrokerType.FOREX,
        display_name="IG Markets",
        description="IG REST and Streaming API",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD", "BRACKET"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "SAXO": BrokerEntity(
        broker_id="SAXO",
        broker_type=BrokerType.FOREX,
        display_name="Saxo Bank OpenAPI",
        description="Saxo Bank multi-asset OpenAPI",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD", "EQUITIES", "OPTIONS"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "PEPPERSTONE": BrokerEntity(
        broker_id="PEPPERSTONE",
        broker_type=BrokerType.FOREX,
        display_name="Pepperstone",
        description="Pepperstone cTrader / MT5 institutional liquidity",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD"],
        status="ACTIVE",
        execution_node_required=True,
    ),
    "ICMARKETS": BrokerEntity(
        broker_id="ICMARKETS",
        broker_type=BrokerType.FOREX,
        display_name="IC Markets",
        description="IC Markets Raw Spread MT5/cTrader execution",
        supported_environments=["DEMO", "LIVE"],
        capabilities=["FOREX", "CFD"],
        status="ACTIVE",
        execution_node_required=True,
    ),

    # --- Multi-Asset Brokers ---
    "IBKR": BrokerEntity(
        broker_id="IBKR",
        broker_type=BrokerType.MULTI_ASSET,
        display_name="Interactive Brokers",
        description="Interactive Brokers Client Portal Gateway / TWS API",
        supported_environments=["PAPER", "LIVE"],
        capabilities=["EQUITIES", "OPTIONS", "FUTURES", "FOREX", "BRACKET", "MULTI_ACCOUNT"],
        status="ACTIVE",
        execution_node_required=False,
    ),
    "ALPACA": BrokerEntity(
        broker_id="ALPACA",
        broker_type=BrokerType.MULTI_ASSET,
        display_name="Alpaca Trading",
        description="Alpaca Commission-Free Stock & Crypto API",
        supported_environments=["PAPER", "LIVE"],
        capabilities=["EQUITIES", "CRYPTO", "BRACKET", "FRACTIONAL"],
        status="ACTIVE",
        execution_node_required=False,
    ),
}
