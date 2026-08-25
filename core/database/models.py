"""Alpha Trading 305 - Comprehensive Database Models (PostgreSQL + TimescaleDB + SQLite)."""

from datetime import datetime, timezone
import hashlib
import json
import uuid
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def generate_uuid() -> str:
    """Generate unique string UUID."""
    return str(uuid.uuid4())


# ==============================================================================
# 1. CORE RELATIONAL ENTITIES
# ==============================================================================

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
    accounts = relationship("Account", back_populates="user", cascade="all, delete-orphan")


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


class Account(Base):
    """Trading account portfolio ledger entity."""
    __tablename__ = "accounts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    account_name = Column(String(64), nullable=False)
    account_number = Column(String(64), unique=True, index=True, nullable=False)
    account_type = Column(String(32), default="PAPER")  # PAPER | LIVE
    currency = Column(String(8), default="USD")
    cash_balance = Column(Float, default=100000.0, nullable=False)
    total_equity = Column(Float, default=100000.0, nullable=False)
    margin_available = Column(Float, default=100000.0, nullable=False)
    margin_used = Column(Float, default=0.0, nullable=False)
    gross_leverage = Column(Float, default=0.0, nullable=False)
    max_leverage_tier = Column(Float, default=2.0, nullable=False)
    status = Column(String(32), default="ACTIVE", index=True)  # ACTIVE | FROZEN | RESTRICTED | SUSPENDED
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="accounts")
    orders = relationship("OrderRecord", back_populates="account")
    positions = relationship("PositionRecord", back_populates="account")
    risk_limits = relationship("RiskLimit", back_populates="account", uselist=False)


class Strategy(Base):
    """Quantitative & AI-hybrid strategy registry."""
    __tablename__ = "strategies"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    strategy_code = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    category = Column(String(32), default="QUANT")  # QUANT | AI_HYBRID | SYSTEMATIC | ARBITRAGE
    description = Column(Text, nullable=True)
    status = Column(String(32), default="AUTHORIZED", index=True)  # AUTHORIZED | SUSPENDED | RETIRED | BACKTEST_ONLY
    risk_tier = Column(String(16), default="MEDIUM")  # LOW | MEDIUM | HIGH
    max_allocation_pct = Column(Float, default=15.0)  # Max % of portfolio NAV
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    orders = relationship("OrderRecord", back_populates="strategy")


class Asset(Base):
    """Traded instrument registry."""
    __tablename__ = "assets"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    symbol = Column(String(32), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    asset_class = Column(String(32), default="EQUITY", nullable=False)  # EQUITY | ETF | CRYPTO | FX | COMMODITY
    exchange = Column(String(64), default="NASDAQ")
    sector = Column(String(64), nullable=True)
    lot_size = Column(Float, default=1.0)
    tick_size = Column(Float, default=0.01)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class OrderRecord(Base):
    """Order state machine lifecycle records."""
    __tablename__ = "orders"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    order_id = Column(String(64), unique=True, index=True, nullable=False)
    client_order_id = Column(String(64), unique=True, index=True, nullable=False)
    account_id = Column(String(36), ForeignKey("accounts.id"), nullable=True)
    strategy_id = Column(String(36), ForeignKey("strategies.id"), nullable=True)
    asset_symbol = Column(String(32), index=True, nullable=False)
    side = Column(String(8), nullable=False)  # BUY | SELL
    order_type = Column(String(16), nullable=False)  # MARKET | LIMIT | STOP_LOSS | TAKE_PROFIT | TWAP | VWAP
    quantity = Column(Float, nullable=False)
    limit_price = Column(Float, nullable=True)
    stop_price = Column(Float, nullable=True)
    status = Column(String(24), default="PENDING", index=True)  # PENDING | SUBMITTED | FILLED | PARTIAL | CANCELLED | REJECTED
    filled_quantity = Column(Float, default=0.0)
    avg_fill_price = Column(Float, default=0.0)
    is_paper = Column(Boolean, default=True)
    submitted_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    account = relationship("Account", back_populates="orders")
    strategy = relationship("Strategy", back_populates="orders")
    trades = relationship("TradeRecord", back_populates="order")


class TradeRecord(Base):
    """Executed trade fill records."""
    __tablename__ = "trades"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trade_id = Column(String(64), unique=True, index=True, nullable=False)
    order_id = Column(String(36), ForeignKey("orders.id"), nullable=False)
    account_id = Column(String(36), ForeignKey("accounts.id"), nullable=True)
    symbol = Column(String(32), index=True, nullable=False)
    side = Column(String(8), nullable=False)
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    commission = Column(Float, default=0.0)
    commission_asset = Column(String(8), default="USD")
    is_liquidity_maker = Column(Boolean, default=False)
    is_paper = Column(Boolean, default=True)
    executed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)

    order = relationship("OrderRecord", back_populates="trades")


class PositionRecord(Base):
    """Active portfolio holdings."""
    __tablename__ = "positions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    account_id = Column(String(36), ForeignKey("accounts.id"), nullable=True)
    asset_symbol = Column(String(32), index=True, nullable=False)
    side = Column(String(8), default="LONG", nullable=False)
    quantity = Column(Float, nullable=False)
    entry_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=False)
    unrealized_pnl = Column(Float, default=0.0)
    realized_pnl = Column(Float, default=0.0)
    liquidation_price = Column(Float, nullable=True)
    is_paper = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    account = relationship("Account", back_populates="positions")


class RiskLimit(Base):
    """Account and Strategy parameterized risk configuration."""
    __tablename__ = "risk_limits"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    account_id = Column(String(36), ForeignKey("accounts.id"), unique=True, nullable=True)
    strategy_id = Column(String(36), ForeignKey("strategies.id"), nullable=True)
    max_daily_drawdown_pct = Column(Float, default=0.04)  # 4%
    max_total_drawdown_pct = Column(Float, default=0.12)  # 12%
    max_gross_leverage = Column(Float, default=2.0)
    max_single_position_pct = Column(Float, default=0.10)  # 10%
    max_crypto_exposure_pct = Column(Float, default=0.25)  # 25%
    max_sector_exposure_pct = Column(Float, default=0.35)  # 35%
    max_order_adv_pct = Column(Float, default=0.02)        # 2%
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    account = relationship("Account", back_populates="risk_limits")


class AuditLogRecord(Base):
    """Cryptographically chained append-only audit trail."""
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    actor = Column(String(64), nullable=False)
    action = Column(String(128), index=True, nullable=False)
    resource = Column(String(128), nullable=False)
    details_json = Column(Text, default="{}")
    ip_address = Column(String(64), nullable=True)
    prev_hash = Column(String(64), nullable=True)
    entry_hash = Column(String(64), nullable=False)

    @staticmethod
    def compute_hash(actor: str, action: str, resource: str, details_json: str, timestamp_str: str, prev_hash: str) -> str:
        """Compute SHA-256 tamper-evident hash for audit entry."""
        payload = f"{actor}|{action}|{resource}|{details_json}|{timestamp_str}|{prev_hash}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()


# ==============================================================================
# 2. TIMESCALEDB TIME-SERIES ENTITIES
# ==============================================================================

class MarketTick(Base):
    """High-frequency market tick time-series (TimescaleDB hypertable target)."""
    __tablename__ = "market_ticks"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    symbol = Column(String(32), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    bid_price = Column(Float, nullable=True)
    ask_price = Column(Float, nullable=True)
    last_price = Column(Float, nullable=False)
    last_size = Column(Float, default=0.0)
    volume = Column(Float, default=0.0)
    exchange = Column(String(32), default="DEFAULT")

    __table_args__ = (
        Index("idx_market_ticks_sym_time", "symbol", "timestamp"),
    )


class OHLCVBar(Base):
    """Aggregated OHLCV candle bars (TimescaleDB hypertable target)."""
    __tablename__ = "ohlcv_bars"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    symbol = Column(String(32), index=True, nullable=False)
    timeframe = Column(String(16), default="1m", index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, default=0.0)
    vwap = Column(Float, nullable=True)
    trades_count = Column(Integer, default=0)

    __table_args__ = (
        Index("idx_ohlcv_bars_sym_tf_time", "symbol", "timeframe", "timestamp"),
    )


class OrderBookDepthSnapshot(Base):
    """L2 order book depth time-series snapshot."""
    __tablename__ = "orderbook_depth"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    symbol = Column(String(32), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    bids_json = Column(Text, nullable=False)  # [[price, size], ...]
    asks_json = Column(Text, nullable=False)  # [[price, size], ...]
    spread = Column(Float, nullable=False)
    depth_imbalance = Column(Float, default=0.0)

    __table_args__ = (
        Index("idx_orderbook_depth_sym_time", "symbol", "timestamp"),
    )


class NewsSentimentEvent(Base):
    """Ingested news headlines with NLP sentiment time-series."""
    __tablename__ = "news_sentiment_events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    fingerprint = Column(String(64), unique=True, index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    source = Column(String(128), nullable=False)
    title = Column(String(512), nullable=False)
    url = Column(String(1024), nullable=True)
    sentiment_score = Column(Float, default=0.0)
    entities_json = Column(Text, default="[]")
    confidence = Column(Float, default=1.0)


# Supporting analytical tables
class MarketSnapshot(Base):
    """Historical and live market OHLCV bars (compatibility alias)."""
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
    decision = Column(String(16), nullable=False)  # APPROVE, ADJUST, REJECT
    proposed_size = Column(Float, nullable=False)
    approved_size = Column(Float, nullable=False)
    reasons_json = Column(Text, default="[]")
    violated_limits_json = Column(Text, default="[]")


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


class SystemAlertRecord(Base):
    """System health alerts and notifications."""
    __tablename__ = "system_alerts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    level = Column(String(16), default="INFO")  # INFO, WARNING, ERROR, CRITICAL
    source = Column(String(64), nullable=False)
    message = Column(Text, nullable=False)
    is_resolved = Column(Boolean, default=False)


# ==============================================================================
# 3. CONTROL CENTER & HARD RISK POLICY ENTITIES
# ==============================================================================

class CapitalAllocationPolicy(Base):
    """Operator Capital Allocation policy (Forex, Stocks, Crypto, Cash Reserve) & Profit policy."""
    __tablename__ = "capital_allocation_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    version = Column(Integer, default=1, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Target allocations (0.0 to 1.0)
    forex_pct = Column(Float, default=0.30, nullable=False)
    stocks_pct = Column(Float, default=0.30, nullable=False)
    crypto_pct = Column(Float, default=0.10, nullable=False)
    cash_reserve_pct = Column(Float, default=0.30, nullable=False)
    
    # Profit distribution policy
    reinvestment_pct = Column(Float, default=0.50, nullable=False)
    profit_reserve_pct = Column(Float, default=0.30, nullable=False)
    withdrawal_target_pct = Column(Float, default=0.20, nullable=False)
    
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    updated_by = Column(String(100), default="operator", nullable=False)


class ForexRiskPolicy(Base):
    """Forex-specific hard deterministic risk parameters."""
    __tablename__ = "forex_risk_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    is_enabled = Column(Boolean, default=True, nullable=False)
    max_capital_allocation_usd = Column(Float, default=3000.0, nullable=False)
    max_gross_exposure_usd = Column(Float, default=10000.0, nullable=False)
    max_single_position_usd = Column(Float, default=1000.0, nullable=False)
    max_leverage = Column(Float, default=30.0, nullable=False)
    risk_per_trade_pct = Column(Float, default=0.01, nullable=False)
    max_daily_loss_usd = Column(Float, default=250.0, nullable=False)
    
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class AgentControlPolicy(Base):
    """AI agent autonomy mode, environment, and asset/strategy execution permissions."""
    __tablename__ = "agent_control_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    operating_mode = Column(String(32), default="SEMI_AUTONOMOUS", nullable=False)  # ADVISORY, SEMI_AUTONOMOUS, FULLY_AUTONOMOUS
    environment = Column(String(16), default="PAPER", nullable=False)  # PAPER, LIVE
    forex_enabled = Column(Boolean, default=True, nullable=False)
    stocks_enabled = Column(Boolean, default=False, nullable=False)
    crypto_enabled = Column(Boolean, default=False, nullable=False)
    strategy_permissions_json = Column(Text, default='{"HMM_MOMENTUM": true, "STAT_ARB": true, "MEAN_REVERSION": true, "BREAKOUT": true}', nullable=False)
    live_confirmation_hash = Column(String(256), nullable=True)
    live_enabled_at = Column(DateTime(timezone=True), nullable=True)
    
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class ConfigurationAuditLog(Base):
    """Immutable audit trail for all Control Center and Risk policy mutations."""
    __tablename__ = "configuration_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    operator = Column(String(100), default="operator", nullable=False)
    ip_address = Column(String(45), nullable=True)
    section = Column(String(50), nullable=False)  # CAPITAL_ALLOCATION, FOREX_RISK, AGENT_CONTROL, SECURITY, AI_CONFIG, NEWS, NOTIFICATIONS
    setting_key = Column(String(100), nullable=False)
    old_value = Column(Text, nullable=False)
    new_value = Column(Text, nullable=False)
    reason = Column(Text, nullable=True)


class SecurityPolicyRecord(Base):
    """Persistent 4-Tier Security & Multi-Factor Auth Configuration."""
    __tablename__ = "security_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mode = Column(String(32), default="MODE_A", nullable=False)  # MODE_A, MODE_B, MODE_C, MODE_D
    password_count_required = Column(Integer, default=1, nullable=False)
    otp_count_required = Column(Integer, default=1, nullable=False)
    enabled_otp_channels_json = Column(Text, default='["TOTP", "EMAIL"]', nullable=False)
    primary_otp_channel = Column(String(32), default="TOTP", nullable=False)
    secondary_otp_channel = Column(String(32), default="EMAIL", nullable=True)
    max_failed_attempts = Column(Integer, default=5, nullable=False)
    lockout_duration_minutes = Column(Integer, default=15, nullable=False)
    otp_expiration_seconds = Column(Integer, default=300, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    updated_by = Column(String(100), default="operator", nullable=False)


class AIProviderPolicy(Base):
    """Persistent AI Provider Model Selection & Task Role Assignments."""
    __tablename__ = "ai_provider_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    primary_provider = Column(String(64), default="openai", nullable=False)
    secondary_provider = Column(String(64), default="anthropic", nullable=False)
    fallback_provider = Column(String(64), default="mock", nullable=False)
    role_assignments_json = Column(Text, default='{"MACRO": "openai", "TECHNICAL": "anthropic", "FUNDAMENTAL": "gemini", "SENTIMENT": "gemini", "DEVILS_ADVOCATE": "anthropic", "SUPERVISOR": "openai", "QUANT": "deepseek"}', nullable=False)
    daily_token_limit = Column(Integer, default=1000000, nullable=False)
    daily_cost_budget_usd = Column(Float, default=25.0, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class MarketIntelligencePolicy(Base):
    """Persistent News & Economic Data Source Configuration."""
    __tablename__ = "market_intelligence_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    enabled_news_sources_json = Column(Text, default='["bloomberg", "reuters", "wsj", "coindesk"]', nullable=False)
    enabled_macro_sources_json = Column(Text, default='["fred", "fmp", "alphavantage"]', nullable=False)
    news_polling_interval_sec = Column(Integer, default=60, nullable=False)
    macro_polling_interval_sec = Column(Integer, default=300, nullable=False)
    min_trust_score_pct = Column(Float, default=0.70, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class NotificationPolicy(Base):
    """Persistent Notification & Alert Channel Configuration."""
    __tablename__ = "notification_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_enabled = Column(Boolean, default=True, nullable=False)
    email_enabled = Column(Boolean, default=True, nullable=False)
    webhooks_enabled = Column(Boolean, default=False, nullable=False)
    alert_on_risk_rejection = Column(Boolean, default=True, nullable=False)
    alert_on_daily_loss_breach = Column(Boolean, default=True, nullable=False)
    alert_on_kill_switch = Column(Boolean, default=True, nullable=False)
    alert_on_security_event = Column(Boolean, default=True, nullable=False)
    alert_on_broker_disconnect = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class SystemPreferencePolicy(Base):
    """Platform Display, Timezone & Personalization Preferences."""
    __tablename__ = "system_preference_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    base_currency = Column(String(8), default="USD", nullable=False)
    display_timezone = Column(String(64), default="UTC", nullable=False)
    ui_theme = Column(String(16), default="dark", nullable=False)
    chart_candle_style = Column(String(16), default="candlestick", nullable=False)
    auto_refresh_interval_sec = Column(Integer, default=5, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class TradingVelocityPolicy(Base):
    """Persistent Trading Velocity, Concurrency Limits & Execution Policy Configuration."""
    __tablename__ = "trading_velocity_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tempo = Column(String(32), default="BALANCED", nullable=False)  # CONSERVATIVE | BALANCED | ACTIVE | AGGRESSIVE | CUSTOM
    max_concurrent_positions = Column(Integer, default=20, nullable=False)
    max_concurrent_orders = Column(Integer, default=10, nullable=False)
    max_trades_per_hour = Column(Integer, default=12, nullable=False)
    max_trades_per_day = Column(Integer, default=40, nullable=False)
    min_entry_interval_sec = Column(Integer, default=60, nullable=False)
    min_ai_confidence_pct = Column(Float, default=70.0, nullable=False)
    min_expected_risk_reward = Column(Float, default=1.80, nullable=False)
    max_active_capital_deployment_pct = Column(Float, default=60.0, nullable=False)
    max_portfolio_exposure_pct = Column(Float, default=55.0, nullable=False)
    asset_limits_json = Column(Text, default='{}', nullable=False)
    configuration_risk_score = Column(Float, default=32.5, nullable=False)
    configuration_risk_level = Column(String(16), default="MODERATE", nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    updated_by = Column(String(100), default="operator", nullable=False)


class AISwarmPolicy(Base):
    """Persistent Adaptive AI Swarm Orchestrator Configuration & Resource Caps."""
    __tablename__ = "ai_swarm_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    swarm_mode = Column(String(32), default="ADAPTIVE", nullable=False)  # FIXED | ADAPTIVE | COST_OPTIMIZED | SPEED_OPTIMIZED | MAXIMUM_INTELLIGENCE | CUSTOM
    max_parallel_agents = Column(Integer, default=16, nullable=False)
    max_agents_per_role = Column(Integer, default=3, nullable=False)
    max_daily_token_budget = Column(Integer, default=2000000, nullable=False)
    max_daily_ai_cost = Column(Float, default=50.0, nullable=False)
    max_request_rate_per_min = Column(Integer, default=60, nullable=False)
    max_ai_latency_sec = Column(Float, default=10.0, nullable=False)
    max_concurrent_ai_requests = Column(Integer, default=8, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    updated_by = Column(String(100), default="operator", nullable=False)


class AIModelRoutingPolicy(Base):
    """Persistent Role-to-Model Routing Matrix Configuration."""
    __tablename__ = "ai_model_routing_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role = Column(String(64), unique=True, index=True, nullable=False)
    primary_model_id = Column(String(64), nullable=False)
    fallback_model_id = Column(String(64), nullable=False)
    priority = Column(Integer, default=1, nullable=False)
    enabled = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class CapitalStateRecord(Base):
    """Authoritative capital, margin, and Daily Loss Lock snapshot record."""
    __tablename__ = "capital_state_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    account_capital = Column(Float, default=400.0, nullable=False)
    cash_balance = Column(Float, default=400.0, nullable=False)
    available_capital = Column(Float, default=400.0, nullable=False)
    deployed_capital = Column(Float, default=0.0, nullable=False)
    reserved_capital = Column(Float, default=0.0, nullable=False)
    unrealized_pnl = Column(Float, default=0.0, nullable=False)
    realized_pnl = Column(Float, default=0.0, nullable=False)
    daily_pnl = Column(Float, default=0.0, nullable=False)
    daily_return_pct = Column(Float, default=0.0, nullable=False)
    peak_equity = Column(Float, default=400.0, nullable=False)
    current_drawdown_pct = Column(Float, default=0.0, nullable=False)
    max_allowed_daily_drawdown_pct = Column(Float, default=1.5, nullable=False)
    max_daily_loss_usd = Column(Float, default=6.0, nullable=False)
    is_daily_loss_locked = Column(Boolean, default=False, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class TradeCostBreakdown(Base):
    """Normalized transaction cost attribution per trade."""
    __tablename__ = "trade_cost_breakdowns"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trade_id = Column(String(64), unique=True, index=True, nullable=False)
    symbol = Column(String(32), index=True, nullable=False)
    asset_class = Column(String(32), nullable=False)
    strategy_id = Column(String(64), index=True, nullable=False)
    quantity = Column(Float, nullable=False)
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float, nullable=False)
    gross_pnl_usd = Column(Float, nullable=False)
    fees_usd = Column(Float, nullable=False)
    spread_usd = Column(Float, nullable=False)
    slippage_usd = Column(Float, nullable=False)
    ai_cost_usd = Column(Float, nullable=False)
    market_impact_usd = Column(Float, nullable=False)
    total_friction_usd = Column(Float, nullable=False)
    net_pnl_usd = Column(Float, nullable=False)
    net_return_pct = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class DrawdownGovernorState(Base):
    """Persistent state of the Drawdown Governor & Profit Protection."""
    __tablename__ = "drawdown_governor_states"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stage = Column(String(32), default="NORMAL", nullable=False)
    profit_protection_mode = Column(String(32), default="NORMAL", nullable=False)
    consecutive_losses = Column(Integer, default=0, nullable=False)
    peak_daily_profit_usd = Column(Float, default=0.0, nullable=False)
    daily_loss_limit_pct = Column(Float, default=1.5, nullable=False)
    allow_new_entries = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class OpportunityFlowMetric(Base):
    """Opportunity funnel telemetry snapshot."""
    __tablename__ = "opportunity_flow_metrics"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    scanned_count = Column(Integer, default=0, nullable=False)
    qualified_count = Column(Integer, default=0, nullable=False)
    rejected_count = Column(Integer, default=0, nullable=False)
    ai_analyzed_count = Column(Integer, default=0, nullable=False)
    risk_approved_count = Column(Integer, default=0, nullable=False)
    executed_count = Column(Integer, default=0, nullable=False)
    qualification_rate_pct = Column(Float, default=0.0, nullable=False)
    execution_rate_pct = Column(Float, default=0.0, nullable=False)
    rejection_rate_pct = Column(Float, default=0.0, nullable=False)
    recorded_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))




