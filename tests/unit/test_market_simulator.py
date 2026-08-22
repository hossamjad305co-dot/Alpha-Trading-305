"""Unit tests for the High-Performance Market Data Simulator."""

import pytest
from data.simulator.market_simulator import (
    MarketRegimeType,
    MarketSimulator,
    market_simulator,
)


@pytest.fixture
def sim():
    return MarketSimulator()


def test_simulator_normal_tick_generation(sim):
    """Verify normal tick has positive prices, valid spread, and UTC timestamp."""
    tick = sim.generate_tick("AAPL", regime=MarketRegimeType.NORMAL)
    assert tick is not None
    assert tick.symbol == "AAPL"
    assert tick.last_price > 0.0
    assert tick.bid_price <= tick.ask_price
    assert "T" in tick.timestamp
    assert tick.last_size > 0.0


def test_simulator_fault_injection_disconnect(sim):
    """Verify disconnect regime drops packet and returns None."""
    tick = sim.generate_tick("AAPL", regime=MarketRegimeType.DISCONNECT)
    assert tick is None


def test_simulator_fault_injection_duplicates(sim):
    """Verify duplicate tick emission."""
    sim.generate_tick("NVDA", regime=MarketRegimeType.NORMAL)
    dup = sim.generate_tick("NVDA", regime=MarketRegimeType.DUPLICATE_TICKS)
    assert dup is not None
    assert dup.is_duplicate is True


def test_simulator_fault_injection_malformed(sim):
    """Verify malformed packet generation for ingestion stress testing."""
    tick = sim.generate_tick("BTC/USDT", regime=MarketRegimeType.MALFORMED_MESSAGES)
    assert tick is not None
    assert tick.is_malformed is True
    assert tick.last_price < 0.0 or tick.symbol == ""


def test_simulator_flash_crash_regime(sim):
    """Verify flash crash applies strong negative drift."""
    initial_price = sim.current_prices["SPY"]
    for _ in range(5):
        sim.generate_tick("SPY", regime=MarketRegimeType.FLASH_CRASH)
    final_price = sim.current_prices["SPY"]
    assert final_price < initial_price


def test_simulator_orderbook_depth(sim):
    """Verify L2 order book depth levels, bids, and asks."""
    depth = sim.generate_orderbook_depth("ETH/USDT", depth_levels=5)
    assert depth["symbol"] == "ETH/USDT"
    assert len(depth["bids"]) == 5
    assert len(depth["asks"]) == 5
    assert depth["bids"][0][0] < depth["asks"][0][0]  # Best bid < Best ask
    assert depth["spread"] > 0.0
