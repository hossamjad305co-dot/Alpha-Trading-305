"""Unit tests for Multi-Asset and Crypto Adapters (IBKR, Alpaca, Binance, Bybit, Kraken, Coinbase, OKX)."""

import pytest
from core.schemas.instruments import AssetClass, BrokerEnvironment
from execution.brokers.crypto import (
    BinanceBrokerAdapter,
    BybitBrokerAdapter,
    CoinbaseBrokerAdapter,
    KrakenBrokerAdapter,
    OkxBrokerAdapter,
)
from execution.brokers.multi.alpaca_adapter import AlpacaBrokerAdapter
from execution.brokers.multi.interactive_brokers_adapter import InteractiveBrokersAdapter


@pytest.mark.asyncio
async def test_ibkr_and_alpaca_adapters():
    """Verify IBKR and Alpaca paper adapters."""
    ibkr = InteractiveBrokersAdapter(environment=BrokerEnvironment.PAPER)
    alpaca = AlpacaBrokerAdapter(environment=BrokerEnvironment.PAPER)

    # IBKR
    ibkr_health = await ibkr.health_check()
    assert ibkr_health["status"] == "CONNECTED"
    ibkr_order = await ibkr.submit_order(symbol="AAPL", side="BUY", quantity=10.0)
    assert ibkr_order["status"] == "FILLED"
    await ibkr.flatten_all()

    # Alpaca
    alpaca_health = await alpaca.health_check()
    assert alpaca_health["status"] in ["CONNECTED", "CONNECTED_SANDBOX"]
    alpaca_order = await alpaca.submit_order(symbol="NVDA", side="BUY", quantity=5.0)
    assert alpaca_order["status"] == "FILLED"
    await alpaca.flatten_all()


@pytest.mark.asyncio
async def test_all_crypto_exchange_adapters():
    """Verify Binance, Bybit, Kraken, Coinbase, and OKX testnet adapters."""
    crypto_adapters = [
        BinanceBrokerAdapter(),
        BybitBrokerAdapter(),
        KrakenBrokerAdapter(),
        CoinbaseBrokerAdapter(),
        OkxBrokerAdapter(),
    ]

    for adapter in crypto_adapters:
        health = await adapter.health_check()
        assert health["status"] in ["CONNECTED", "CONNECTED_SANDBOX"]
        assert health["environment"] in ["TESTNET", "SANDBOX"]

        inst = await adapter.get_instrument("BTCUSDT")
        assert inst.asset_class == AssetClass.CRYPTO

        md = await adapter.get_market_data("BTCUSDT")
        assert md["bid"] > 1000.0

        order = await adapter.submit_order(symbol="BTCUSDT", side="BUY", quantity=0.05)
        assert order["status"] == "FILLED"

        fills = await adapter.get_fills()
        assert len(fills) >= 1
        assert "fee" in fills[0]

        await adapter.flatten_all()
