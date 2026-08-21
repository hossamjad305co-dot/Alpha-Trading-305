"""Alpha Trading 305 - SQLAlchemy ORM Database Models."""

from datetime import datetime, timezone
import uuid
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def generate_uuid() -> str:
    """Generate unique string UUID."""
    return str(uuid.uuid4())


class User(Base):
    """Platform operator user accounts."""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    username = Column(String(64), unique=True, index=True, nullable=False)
    email = Column(String(128), unique=True, index=True, nullable=False)
    hashed_password = Column(String(256), nullable=False)
    role = Column(String(32), default="viewer", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    credentials = relationship("CredentialReference", back_populates="user", cascade="all, delete-orphan")


class CredentialReference(Base):
    """Encrypted credential vault references (never stores plaintext keys)."""
    __tablename__ = "credential_references"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    provider = Column(String(64), index=True, nullable=False)  # openai, anthropic, binance, ibkr, etc.
    category = Column(String(32), nullable=False)  # ai, market_data, broker, social, notification
    account_type = Column(String(32), default="paper")  # paper | live
    encrypted_payload = Column(Text, nullable=False)  # AES-256-GCM ciphertext
    masked_identifier = Column(String(64), nullable=False)  # sk-...4a9f
    is_active = Column(Boolean, default=True)
    is_validated = Column(Boolean, default=False)
    permissions = Column(String(128), default="read_only")  # read_only | paper_trading | live_trading
    last_validated = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="credentials")


class Asset(Base):
    """Traded instrument registry."""
    __tablename__ = "assets"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    symbol = Column(String(32), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    asset_class = Column(String(32), default="EQUITY", nullable=False)
    exchange = Column(String(64), default="NASDAQ")
    sector = Column(String(64), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class MarketSnapshot(Base):
    """Historical and live market OHLCV bars."""
    __tablename__ = "market_snapshots"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    symbol = Column(String(32), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, default=0.0)
    vwap = Column(Float, nullable=True)


class NewsArticle(Base):
    """Ingested news headlines with NLP sentiment analysis."""
    __tablename__ = "news_articles"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    fingerprint = Column(String(64), unique=True, index=True, nullable=False)
    title = Column(String(512), nullable=False)
    url = Column(String(1024), nullable=True)
    source = Column(String(128), nullable=False)
    published_at = Column(DateTime(timezone=True), index=True, nullable=False)
    summary = Column(Text, nullable=True)
    sentiment_score = Column(Float, default=0.0)
    entities_json = Column(Text, default="[]")
    reliability_score = Column(Float, default=1.0)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class AgentAnalysisRecord(Base):
    """Historical records of structured agent analyses."""
    __tablename__ = "agent_analyses"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    agent_name = Column(String(64), index=True, nullable=False)
    asset_symbol = Column(String(32), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    thesis = Column(Text, nullable=False)
    bull_case = Column(Text, nullable=False)
    bear_case = Column(Text, nullable=False)
    evidence_json = Column(Text, default="[]")
    score = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    risk_flags_json = Column(Text, default="[]")
    invalidation_json = Column(Text, default="[]")


class ConsensusDecisionRecord(Base):
    """Historical records of multi-agent debate consensus."""
    __tablename__ = "consensus_decisions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    asset_symbol = Column(String(32), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    consensus_score = Column(Float, nullable=False)
    weighted_confidence = Column(Float, nullable=False)
    market_regime = Column(String(32), default="SIDEWAYS_LOW_VOL")
    recommendation = Column(String(16), nullable=False)  # BUY, SELL, HOLD
    target_allocation_pct = Column(Float, default=0.0)
    disagreement_index = Column(Float, default=0.0)
    debate_summary = Column(Text, default="")
    agent_outputs_json = Column(Text, default="[]")


class RiskCheckRecord(Base):
    """Deterministic Risk Engine audit records."""
    __tablename__ = "risk_checks"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    asset_symbol = Column(String(32), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    decision = Column(String(16), nullable=False)  # APPROVE, REDUCE, BLOCK
    proposed_size = Column(Float, nullable=False)
    approved_size = Column(Float, nullable=False)
    reasons_json = Column(Text, default="[]")
    violated_limits_json = Column(Text, default="[]")


class OrderRecord(Base):
    """Paper and live order lifecycle records."""
    __tablename__ = "orders"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    order_id = Column(String(64), unique=True, index=True, nullable=False)
    asset_symbol = Column(String(32), index=True, nullable=False)
    side = Column(String(8), nullable=False)  # BUY, SELL
    order_type = Column(String(16), nullable=False)  # MARKET, LIMIT, STOP_LOSS
    quantity = Column(Float, nullable=False)
    limit_price = Column(Float, nullable=True)
    stop_price = Column(Float, nullable=True)
    status = Column(String(24), default="PENDING", index=True)
    filled_quantity = Column(Float, default=0.0)
    avg_fill_price = Column(Float, default=0.0)
    is_paper = Column(Boolean, default=True)
    submitted_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class PositionRecord(Base):
    """Active portfolio holdings."""
    __tablename__ = "positions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    asset_symbol = Column(String(32), unique=True, index=True, nullable=False)
    side = Column(String(8), default="LONG", nullable=False)
    quantity = Column(Float, nullable=False)
    entry_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=False)
    unrealized_pnl = Column(Float, default=0.0)
    realized_pnl = Column(Float, default=0.0)
    is_paper = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class PortfolioSnapshotRecord(Base):
    """Historical NAV and equity snapshots."""
    __tablename__ = "portfolio_snapshots"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    total_equity = Column(Float, nullable=False)
    cash = Column(Float, nullable=False)
    margin_used = Column(Float, default=0.0)
    unrealized_pnl = Column(Float, default=0.0)
    realized_pnl = Column(Float, default=0.0)
    is_paper = Column(Boolean, default=True)


class BacktestRunRecord(Base):
    """Backtesting and walk-forward experiment results."""
    __tablename__ = "backtest_runs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    strategy_name = Column(String(128), index=True, nullable=False)
    symbol = Column(String(32), nullable=False)
    start_date = Column(String(32), nullable=False)
    end_date = Column(String(32), nullable=False)
    total_return = Column(Float, nullable=False)
    cagr = Column(Float, nullable=False)
    sharpe = Column(Float, nullable=False)
    sortino = Column(Float, nullable=False)
    max_drawdown = Column(Float, nullable=False)
    win_rate = Column(Float, nullable=False)
    profit_factor = Column(Float, nullable=False)
    metrics_json = Column(Text, default="{}")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class LearningOutcomeRecord(Base):
    """Feedback loop outcome tracking for AI calibration."""
    __tablename__ = "learning_outcomes"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    agent_name = Column(String(64), index=True, nullable=False)
    asset_symbol = Column(String(32), index=True, nullable=False)
    predicted_score = Column(Float, nullable=False)
    predicted_at = Column(DateTime(timezone=True), nullable=False)
    actual_return_1h = Column(Float, nullable=True)
    actual_return_4h = Column(Float, nullable=True)
    actual_return_24h = Column(Float, nullable=True)
    actual_return_7d = Column(Float, nullable=True)
    brier_score = Column(Float, nullable=True)
    error_type = Column(String(32), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class AuditLogRecord(Base):
    """Immutable audit trail for regulatory and operational compliance."""
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    actor = Column(String(64), nullable=False)
    action = Column(String(128), index=True, nullable=False)
    resource = Column(String(128), nullable=False)
    details_json = Column(Text, default="{}")
    ip_address = Column(String(64), nullable=True)


class SystemAlertRecord(Base):
    """System health alerts and notifications."""
    __tablename__ = "system_alerts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    level = Column(String(16), default="INFO")  # INFO, WARNING, ERROR, CRITICAL
    source = Column(String(64), nullable=False)
    message = Column(Text, nullable=False)
    is_resolved = Column(Boolean, default=False)
