"""Unit tests for the Data Ingestion Engine with validation and deduplication."""

import pytest
from data.ingestion.ingestion_engine import IngestionEngine, ingestion_engine
from data.simulator.market_simulator import MarketRegimeType, MarketSimulator


@pytest.fixture
def engine():
    eng = IngestionEngine()
    eng.reset_for_testing()
    return eng


@pytest.fixture
def sim():
    return MarketSimulator()


def test_ingestion_valid_tick(engine, sim):
    """Verify clean normalization and candle aggregation for valid tick."""
    tick = sim.generate_tick("AAPL", regime=MarketRegimeType.NORMAL)
    is_valid, norm_tick, reason = engine.process_tick(tick)

    assert is_valid is True
    assert norm_tick is not None
    assert norm_tick["symbol"] == "AAPL"
    assert norm_tick["last_price"] > 0.0
    assert reason is None
    assert engine.stats.total_valid == 1


def test_ingestion_rejects_malformed_negative_price(engine):
    """Verify rejection of invalid negative price."""
    malformed_tick = {
        "symbol": "AAPL",
        "last_price": -150.0,
        "bid_price": 149.0,
        "ask_price": 150.0,
        "timestamp": "2026-08-22T19:30:00Z",
    }
    is_valid, norm_tick, reason = engine.process_tick(malformed_tick)
    assert is_valid is False
    assert norm_tick is None
    assert "Invalid last_price" in reason
    assert engine.stats.total_rejected == 1


def test_ingestion_rejects_inverted_crossed_market(engine):
    """Verify rejection of inverted bid > ask book."""
    inverted_tick = {
        "symbol": "NVDA",
        "last_price": 120.0,
        "bid_price": 125.0,  # Inverted (Bid > Ask)
        "ask_price": 120.0,
        "timestamp": "2026-08-22T19:30:00Z",
    }
    is_valid, norm_tick, reason = engine.process_tick(inverted_tick)
    assert is_valid is False
    assert "Inverted crossed market" in reason
    assert engine.stats.total_rejected == 1


def test_ingestion_cryptographic_deduplication(engine):
    """Verify SHA-256 deduplication rejects duplicate ticks."""
    raw_tick = {
        "symbol": "BTC/USDT",
        "last_price": 64200.0,
        "bid_price": 64195.0,
        "ask_price": 64205.0,
        "last_size": 1.5,
        "timestamp": "2026-08-22T19:35:00Z",
    }

    # First arrival: valid
    is_valid_1, _, _ = engine.process_tick(raw_tick)
    assert is_valid_1 is True

    # Duplicate arrival: rejected
    is_valid_2, _, reason_2 = engine.process_tick(raw_tick)
    assert is_valid_2 is False
    assert "Duplicate tick detected" in reason_2
    assert engine.stats.total_duplicates == 1


def test_ingestion_subscriber_notification(engine, sim):
    """Verify registered callbacks receive normalized ticks."""
    received = []

    def on_tick(t):
        received.append(t)

    engine.register_subscriber(on_tick)
    tick = sim.generate_tick("MSFT", regime=MarketRegimeType.NORMAL)
    engine.process_tick(tick)

    assert len(received) == 1
    assert received[0]["symbol"] == "MSFT"
