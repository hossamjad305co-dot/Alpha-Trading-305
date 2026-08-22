"""Unit tests for Normalized Canonical Instrument Model."""

import pytest
from core.schemas.instruments import AssetClass, Instrument


def test_forex_direct_quote_pip_calculation():
    """Verify EUR/USD 1 standard lot pip calculation equals $10.00."""
    inst = Instrument(
        broker="OANDA",
        symbol="EUR_USD",
        asset_class=AssetClass.FOREX,
        base_currency="EUR",
        quote_currency="USD",
        tick_size=0.00001,
        pip_size=0.0001,
        contract_size=100000.0,  # Standard lot
        min_quantity=1.0,
        price_precision=5,
        quantity_precision=0,
        leverage=30.0,
        margin_requirement=0.0333,
    )
    # 1.0 lot of EUR/USD: Pip Value = 0.0001 * (100,000 * 1.0) = $10.00
    pip_val = inst.calculate_pip_value(exchange_rate=1.0850, lot_quantity=1.0)
    assert round(pip_val, 2) == 10.00

    # 0.10 mini lot = $1.00
    pip_val_mini = inst.calculate_pip_value(exchange_rate=1.0850, lot_quantity=0.10)
    assert round(pip_val_mini, 2) == 1.00


def test_forex_indirect_quote_pip_calculation():
    """Verify USD/JPY pip calculation using exchange rate."""
    inst = Instrument(
        broker="OANDA",
        symbol="USD_JPY",
        asset_class=AssetClass.FOREX,
        base_currency="USD",
        quote_currency="JPY",
        tick_size=0.001,
        pip_size=0.01,
        contract_size=100000.0,
        min_quantity=1.0,
        price_precision=3,
        quantity_precision=0,
        leverage=30.0,
        margin_requirement=0.0333,
    )
    # 1.0 lot of USD/JPY at 150.00: Pip Value = (0.01 / 150.0) * 100,000 = $6.67
    pip_val = inst.calculate_pip_value(exchange_rate=150.00, lot_quantity=1.0)
    assert round(pip_val, 2) == 6.67


def test_crypto_instrument_specs():
    """Verify Crypto BTCUSDT contract specification."""
    inst = Instrument(
        broker="Binance",
        symbol="BTCUSDT",
        asset_class=AssetClass.CRYPTO,
        base_currency="BTC",
        quote_currency="USDT",
        tick_size=0.01,
        pip_size=1.0,
        contract_size=1.0,
        min_quantity=0.001,
        price_precision=2,
        quantity_precision=4,
        leverage=1.0,
        margin_requirement=1.0,
    )
    assert inst.asset_class == AssetClass.CRYPTO
    assert inst.min_quantity == 0.001
