"""Unit tests for all 7 Forex Broker Adapters: OANDA, FXCM, FOREX.com, IG, Saxo, Pepperstone, IC Markets."""

import pytest
from core.schemas.instruments import AssetClass, BrokerEnvironment
from execution.brokers.forex import (
    ForexComBrokerAdapter,
    FxcmBrokerAdapter,
    IcMarketsBrokerAdapter,
    IgBrokerAdapter,
    OandaBrokerAdapter,
    PepperstoneBrokerAdapter,
    SaxoBrokerAdapter,
)


@pytest.mark.asyncio
async def test_oanda_adapter_full_lifecycle():
    """Verify OANDA v20 full lifecycle: health, market data, order, cancel, flatten, reconcile."""
    adapter = OandaBrokerAdapter(environment=BrokerEnvironment.DEMO)
    
    # 1. Authenticate & Health
    auth = await adapter.authenticate()
    assert auth is True
    health = await adapter.health_check()
    assert health["broker"] == "OANDA"
    assert health["status"] in ["CONNECTED", "CONNECTED_SANDBOX"]

    # 2. Account Status & Balances
    acc = await adapter.account_status()
    assert acc["equity"] >= 100000.0
    balances = await adapter.get_balances()
    assert len(balances) >= 1

    # 3. Market Data & Instrument
    inst = await adapter.get_instrument("EUR_USD")
    assert inst.asset_class == AssetClass.FOREX
    md = await adapter.get_market_data("EUR_USD")
    assert md["bid"] > 0.0
    assert md["ask"] >= md["bid"]
    assert md["spread_pips"] > 0.0

    # 4. Submit Order (1.0 lot = 100,000 units)
    order = await adapter.submit_order(symbol="EUR_USD", side="BUY", quantity=1.0, stop_loss=1.0750, take_profit=1.1000)
    assert order["status"] == "FILLED"
    assert order["units"] == 100000

    positions = await adapter.get_positions()
    assert len(positions) == 1
    assert positions[0]["symbol"] == "EUR_USD"

    # 5. Fills
    fills = await adapter.get_fills()
    assert len(fills) >= 1

    # 6. Flatten & Reconcile
    flatten_res = await adapter.flatten_all()
    assert flatten_res["closed_positions_count"] == 1
    rec = await adapter.reconcile()
    assert rec["status"] == "RECONCILED"


@pytest.mark.asyncio
async def test_fxcm_and_forexcom_adapters():
    """Verify FXCM and FOREX.com demo adapters."""
    for cls in [FxcmBrokerAdapter, ForexComBrokerAdapter]:
        adapter = cls(environment=BrokerEnvironment.DEMO)
        health = await adapter.health_check()
        assert health["status"] in ["CONNECTED", "CONNECTED_SANDBOX"]

        order = await adapter.submit_order(symbol="GBP_USD", side="SELL", quantity=0.50)
        assert order["status"] == "FILLED"
        assert order["lots"] == 0.50

        flatten = await adapter.flatten_all()
        assert flatten["closed_positions_count"] == 1


@pytest.mark.asyncio
async def test_ig_saxo_pepperstone_icmarkets_adapters():
    """Verify IG, Saxo, Pepperstone, and IC Markets adapters."""
    adapters = [
        IgBrokerAdapter(),
        SaxoBrokerAdapter(),
        PepperstoneBrokerAdapter(),
        IcMarketsBrokerAdapter(),
    ]
    for adapter in adapters:
        auth = await adapter.authenticate()
        assert auth is True

        md = await adapter.get_market_data("USD_JPY")
        assert md["bid"] > 0.0

        order = await adapter.submit_order(symbol="USD_JPY", side="BUY", quantity=0.10)
        assert order["status"] == "FILLED"
        assert order["lots"] == 0.10

        acc = await adapter.account_status()
        assert acc["currency"] == "USD"

        await adapter.flatten_all()
