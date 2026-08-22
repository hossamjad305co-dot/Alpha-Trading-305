"""Unit tests for Core Database & TimescaleDB Time-Series Models."""

from datetime import datetime, timezone
import pytest
from core.database.models import (
    Account,
    AuditLogRecord,
    CredentialReference,
    MarketTick,
    NewsSentimentEvent,
    OHLCVBar,
    OrderBookDepthSnapshot,
    OrderRecord,
    PositionRecord,
    RiskLimit,
    Strategy,
    TradeRecord,
    User,
    generate_uuid,
)


def test_uuid_generation():
    """Verify UUIDs are unique and valid format."""
    u1 = generate_uuid()
    u2 = generate_uuid()
    assert u1 != u2
    assert len(u1) == 36


def test_audit_log_hash_integrity():
    """Verify SHA-256 tamper-evident chaining calculation."""
    h1 = AuditLogRecord.compute_hash(
        actor="ADMIN",
        action="UPDATE_RISK_LIMITS",
        resource="accounts/acc-01",
        details_json='{"max_leverage": 2.0}',
        timestamp_str="2026-08-22T19:30:00Z",
        prev_hash="GENESIS_HASH_00000000000000000000000000000000000000000000000000000000",
    )
    assert len(h1) == 64

    # Identical inputs produce identical hash
    h2 = AuditLogRecord.compute_hash(
        actor="ADMIN",
        action="UPDATE_RISK_LIMITS",
        resource="accounts/acc-01",
        details_json='{"max_leverage": 2.0}',
        timestamp_str="2026-08-22T19:30:00Z",
        prev_hash="GENESIS_HASH_00000000000000000000000000000000000000000000000000000000",
    )
    assert h1 == h2

    # Modified details produce completely different hash
    h3 = AuditLogRecord.compute_hash(
        actor="ADMIN",
        action="UPDATE_RISK_LIMITS",
        resource="accounts/acc-01",
        details_json='{"max_leverage": 3.0}',
        timestamp_str="2026-08-22T19:30:00Z",
        prev_hash="GENESIS_HASH_00000000000000000000000000000000000000000000000000000000",
    )
    assert h1 != h3


def test_core_entities_instantiation():
    """Verify that all core relational entities instantiate with proper fields."""
    user = User(username="trader1", email="trader1@alpha305.internal", hashed_password="fakehash", role="trader")
    assert user.role == "trader"

    account = Account(account_name="Master Paper Portfolio", account_number="ACC-PAPER-305", cash_balance=100000.0, status="ACTIVE")
    assert account.cash_balance == 100000.0
    assert account.status == "ACTIVE"

    strategy = Strategy(strategy_code="STRAT-MOM-01", name="Momentum Breakout", category="QUANT", status="AUTHORIZED")
    assert strategy.status == "AUTHORIZED"

    order = OrderRecord(
        order_id="ord-01",
        client_order_id="cl-01",
        asset_symbol="AAPL",
        side="BUY",
        order_type="LIMIT",
        quantity=50.0,
        limit_price=175.0,
        status="PENDING",
        is_paper=True,
    )
    assert order.status == "PENDING"
    assert order.is_paper is True


def test_timescale_entities_instantiation():
    """Verify that all TimescaleDB time-series entities instantiate with proper fields."""
    now = datetime.now(timezone.utc)

    tick = MarketTick(symbol="BTC/USDT", timestamp=now, last_price=64000.0, bid_price=63999.0, ask_price=64001.0)
    assert tick.symbol == "BTC/USDT"
    assert tick.last_price == 64000.0

    bar = OHLCVBar(symbol="ETH/USDT", timeframe="1h", timestamp=now, open=2600.0, high=2650.0, low=2590.0, close=2640.0, volume=1500.0)
    assert bar.timeframe == "1h"
    assert bar.close == 2640.0

    depth = OrderBookDepthSnapshot(
        symbol="SOL/USDT",
        timestamp=now,
        bids_json="[[145.0, 10.0]]",
        asks_json="[[145.1, 12.0]]",
        spread=0.1,
    )
    assert depth.spread == 0.1

    news = NewsSentimentEvent(
        fingerprint="fp-news-01",
        timestamp=now,
        source="Reuters",
        title="Fed Signals Interest Rate Cut Ahead",
        sentiment_score=0.72,
    )
    assert news.sentiment_score == 0.72
