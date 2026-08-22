"""Unit tests for Platform Adapters: MetaTrader 5, MetaTrader 4, and cTrader Open API."""

import pytest
from core.schemas.instruments import AssetClass, BrokerEnvironment
from execution.brokers.platforms.ctrader_adapter import CTraderBrokerAdapter
from execution.brokers.platforms.mt4_adapter import MetaTrader4BrokerAdapter
from execution.brokers.platforms.mt5_adapter import MetaTrader5BrokerAdapter


@pytest.mark.asyncio
async def test_mt5_bridge_adapter_lifecycle():
    """Verify MT5 bridge adapter functionality."""
    adapter = MetaTrader5BrokerAdapter(environment=BrokerEnvironment.DEMO)
    
    health = await adapter.health_check()
    assert health["broker"] == "MetaTrader 5"
    assert health["bridge_mode"] == "ZERO_MQ_IPC_SOCKET"

    inst = await adapter.get_instrument("EURUSD")
    assert inst.asset_class == AssetClass.FOREX
    assert inst.leverage == 100.0

    order = await adapter.submit_order(symbol="EURUSD", side="BUY", quantity=0.20, stop_loss=1.0800)
    assert order["status"] == "FILLED"
    assert "ticket" in order
    assert order["magic_number"] == 305305

    positions = await adapter.get_positions()
    assert len(positions) == 1

    flatten = await adapter.flatten_all()
    assert flatten["closed_positions_count"] == 1


@pytest.mark.asyncio
async def test_mt4_bridge_adapter():
    """Verify MT4 bridge adapter."""
    adapter = MetaTrader4BrokerAdapter(environment=BrokerEnvironment.DEMO)
    health = await adapter.health_check()
    assert health["broker"] == "MetaTrader 4"

    order = await adapter.submit_order(symbol="GBPUSD", side="SELL", quantity=0.10)
    assert order["status"] == "FILLED"
    await adapter.flatten_all()


@pytest.mark.asyncio
async def test_ctrader_openapi_adapter():
    """Verify cTrader Open API adapter."""
    adapter = CTraderBrokerAdapter(environment=BrokerEnvironment.DEMO)
    health = await adapter.health_check()
    assert health["broker"] == "cTrader"
    assert health["api_version"] == "OpenAPI_2.0"

    order = await adapter.submit_order(symbol="EUR_USD", side="BUY", quantity=0.50)
    assert order["status"] == "FILLED"
    await adapter.flatten_all()
