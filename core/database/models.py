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
    JSON,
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
    account_status = Column(String(32), default="ACTIVE", nullable=False)  # ACTIVE | SUSPENDED | LOCKED
    must_change_password = Column(Boolean, default=False, nullable=False)
    totp_status = Column(String(32), default="NOT_ENROLLED", nullable=False)  # NOT_ENROLLED | ENROLLED
    totp_secret_encrypted = Column(Text, nullable=True)
    recovery_codes_hashed = Column(Text, nullable=True)  # JSON array of sha256 hashes
    failed_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime(timezone=True), nullable=True)
    oauth_provider = Column(String(32), nullable=True)  # google | facebook | local
    oauth_id = Column(String(128), nullable=True)
    token_version = Column(Integer, default=1, nullable=False)
    last_login_at = Column(DateTime(timezone=True), nullable=True)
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


# ==============================================================================
# 4. DYNAMIC OPERATOR CONTROL PLATFORM ENTITIES
# ==============================================================================

class AIProviderRecord(Base):
    """Configurable AI Provider connections (API & local endpoints)."""
    __tablename__ = "ai_provider_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    provider_id = Column(String(64), unique=True, index=True, nullable=False)  # openai, xai, deepseek, ollama_1, etc.
    display_name = Column(String(128), nullable=False)
    provider_type = Column(String(64), nullable=False)  # OPENAI, XAI, GEMINI, ANTHROPIC, DEEPSEEK, KIMI, OLLAMA, VLLM, CUSTOM_REST
    api_base_url = Column(String(256), nullable=False)
    credential_ref_id = Column(String(36), ForeignKey("credential_references.id"), nullable=True)
    org_id = Column(String(128), nullable=True)
    project_id = Column(String(128), nullable=True)
    account_label = Column(String(128), nullable=True)
    timeout_sec = Column(Float, default=30.0, nullable=False)
    max_retries = Column(Integer, default=3, nullable=False)
    daily_budget_usd = Column(Float, default=25.0, nullable=False)
    monthly_budget_usd = Column(Float, default=500.0, nullable=False)
    priority = Column(Integer, default=1, nullable=False)
    fallback_provider_id = Column(String(64), nullable=True)
    capabilities_json = Column(Text, default='["TEXT_GENERATION"]', nullable=False)
    status = Column(String(32), default="UNCONFIGURED", nullable=False)  # UNCONFIGURED, CONNECTED, ERROR, DISABLED
    quota_status = Column(String(64), default="NORMAL", nullable=False)  # NORMAL, WARNING, EXHAUSTED
    rate_limit_rpm = Column(Integer, default=60, nullable=False)
    rate_limit_tpm = Column(Integer, default=100000, nullable=False)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)
    auto_sync_enabled = Column(Boolean, default=True, nullable=False)
    auto_sync_interval_hours = Column(Integer, default=24, nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    last_tested_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class AIModelRecord(Base):
    """Configurable AI Model specifications & role assignments."""
    __tablename__ = "ai_model_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    model_id = Column(String(128), unique=True, index=True, nullable=False)  # gpt-5.6-sol, grok-4.6, claude-opus-5, etc.
    exact_provider_model_id = Column(String(128), nullable=True)
    provider_id = Column(String(64), index=True, nullable=False)
    display_name = Column(String(128), nullable=False)
    model_alias = Column(String(128), nullable=True)
    model_snapshot = Column(String(128), nullable=True)
    description = Column(Text, nullable=True)
    protocol_version = Column(String(32), default="RESPONSES_V1", nullable=False)  # RESPONSES_V1, ANTHROPIC_MESSAGES_V1, GEMINI_V1BETA, OLLAMA_TAGS_V1
    availability_status = Column(String(64), default="DISCOVERED", nullable=False)  # DISCOVERED, VERIFIED, ACTIVE, DISABLED, PREVIEW, EXPERIMENTAL, DEPRECATED, RETIRED, INACCESSIBLE, DOCUMENTED_NOT_AVAILABLE_TO_ACCOUNT, FAILED_HEALTH_CHECK
    lifecycle_status = Column(String(32), default="STABLE", nullable=False)  # STABLE, PREVIEW, EXPERIMENTAL, DEPRECATED, SUNSET
    capabilities_json = Column(Text, default='["TEXT_GENERATION"]', nullable=False)
    supported_modalities_json = Column(Text, default='["TEXT"]', nullable=False)
    context_window = Column(Integer, default=128000, nullable=False)
    max_output_tokens = Column(Integer, default=4096, nullable=False)
    input_cost_per_1k = Column(Float, default=0.005, nullable=False)
    output_cost_per_1k = Column(Float, default=0.015, nullable=False)
    cached_input_cost_per_1k = Column(Float, default=0.0, nullable=False)
    reasoning_token_cost_per_1k = Column(Float, default=0.0, nullable=False)
    supports_reasoning = Column(Boolean, default=False, nullable=False)
    supports_tools = Column(Boolean, default=True, nullable=False)
    supports_structured_output = Column(Boolean, default=True, nullable=False)
    supports_streaming = Column(Boolean, default=True, nullable=False)
    supports_search = Column(Boolean, default=False, nullable=False)
    supports_caching = Column(Boolean, default=False, nullable=False)
    reasoning_level = Column(String(32), default="HIGH", nullable=False)  # LOW, MEDIUM, HIGH, MAXIMUM
    timeout_sec = Column(Float, default=30.0, nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)
    custom_params_json = Column(Text, default='{}', nullable=False)
    discovered_at = Column(DateTime(timezone=True), nullable=True)
    verified_at = Column(DateTime(timezone=True), nullable=True)
    last_error = Column(Text, nullable=True)
    deprecation_date = Column(DateTime(timezone=True), nullable=True)
    recommended_replacement_id = Column(String(128), nullable=True)
    migration_source_model_id = Column(String(128), nullable=True)
    rollback_model_id = Column(String(128), nullable=True)
    evaluation_score = Column(Float, default=0.0, nullable=False)
    evaluation_results_json = Column(Text, default='{}', nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class AIWorkflowRecord(Base):
    """Customizable Multi-Model Deliberation & Dialectic Workflows."""
    __tablename__ = "ai_workflow_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    workflow_code = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    description = Column(Text, nullable=True)
    markets_json = Column(Text, default='["FOREX", "CRYPTO", "EQUITIES"]', nullable=False)
    task_types_json = Column(Text, default='["MARKET_ANALYSIS", "RISK_EVALUATION"]', nullable=False)
    execution_mode = Column(String(32), default="PARALLEL", nullable=False)  # PARALLEL, SEQUENTIAL, HYBRID
    role_configs_json = Column(Text, default='{}', nullable=False)  # Map of role -> {primary_model, backup_model, weight}
    debate_rounds = Column(Integer, default=2, nullable=False)
    critic_model_id = Column(String(128), default="grok-4.6", nullable=False)
    judge_model_id = Column(String(128), default="gpt-5.6-sol", nullable=False)
    voting_method = Column(String(32), default="WEIGHTED_CONSENSUS", nullable=False)
    confidence_threshold = Column(Float, default=0.70, nullable=False)
    max_cost_usd = Column(Float, default=0.05, nullable=False)
    max_execution_sec = Column(Float, default=15.0, nullable=False)
    required_data_sources_json = Column(Text, default='[]', nullable=False)
    risk_engine_required = Column(Boolean, default=True, nullable=False)
    zero_token_fallback = Column(Boolean, default=True, nullable=False)
    schedule_cron = Column(String(64), nullable=True)
    is_enabled = Column(Boolean, default=True, nullable=False)
    is_template = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))



class MarketDataSourceRecord(Base):
    """Configurable Market Data Feeds & WebSocket Streams."""
    __tablename__ = "market_data_source_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    source_id = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    category = Column(String(64), default="REST_API", nullable=False)  # REST_API, WEBSOCKET, RSS, WEBHOOK, CSV, JSON
    supported_markets_json = Column(Text, default='["FOREX", "CRYPTO"]', nullable=False)
    base_url = Column(String(256), nullable=False)
    ws_url = Column(String(256), nullable=True)
    auth_method = Column(String(32), default="API_KEY", nullable=False)
    credential_ref_id = Column(String(36), ForeignKey("credential_references.id"), nullable=True)
    headers_json = Column(Text, default='{}', nullable=False)
    rate_limit_per_min = Column(Integer, default=60, nullable=False)
    data_classification = Column(String(32), default="REAL_TIME", nullable=False)  # REAL_TIME, DELAYED
    delay_seconds = Column(Integer, default=0, nullable=False)
    timezone = Column(String(64), default="UTC", nullable=False)
    stale_threshold_sec = Column(Integer, default=60, nullable=False)
    symbol_format_json = Column(Text, default='{}', nullable=False)
    field_mapping_json = Column(Text, default='{"price": "last", "bid": "bid", "ask": "ask", "volume": "vol", "timestamp": "time"}', nullable=False)
    priority = Column(Integer, default=1, nullable=False)
    fallback_source_id = Column(String(64), nullable=True)
    status = Column(String(32), default="UNCONFIGURED", nullable=False)  # UNCONFIGURED, CONNECTED, ERROR, DISABLED
    is_enabled = Column(Boolean, default=True, nullable=False)
    last_health_check_at = Column(DateTime(timezone=True), nullable=True)
    last_data_timestamp = Column(DateTime(timezone=True), nullable=True)
    latency_ms = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class MarketEntityRecord(Base):
    """Configurable tradable assets, watchlists, and market mappings."""
    __tablename__ = "market_entity_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    symbol = Column(String(32), unique=True, index=True, nullable=False)  # EUR/USD, BTC/USDT, AAPL
    market_type = Column(String(32), index=True, nullable=False)  # FOREX, CRYPTO, EQUITIES, COMMODITIES
    base_asset = Column(String(16), nullable=False)
    quote_asset = Column(String(16), nullable=False)
    display_name = Column(String(128), nullable=False)
    primary_data_source_id = Column(String(64), nullable=True)
    fallback_data_source_ids_json = Column(Text, default='[]', nullable=False)
    primary_broker_id = Column(String(64), nullable=True)
    ai_workflow_id = Column(String(64), nullable=True)
    strategy_id = Column(String(64), nullable=True)
    risk_profile_id = Column(String(64), nullable=True)
    trading_sessions_json = Column(Text, default='["00:00-23:59"]', nullable=False)
    timezone = Column(String(64), default="UTC", nullable=False)
    stale_threshold_sec = Column(Integer, default=60, nullable=False)
    update_frequency_sec = Column(Integer, default=5, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_paused = Column(Boolean, default=False, nullable=False)
    min_order_size = Column(Float, default=1.0, nullable=False)
    max_order_size = Column(Float, default=100000.0, nullable=False)
    tick_size = Column(Float, default=0.0001, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class InformationSourceRecord(Base):
    """Configurable financial news, macroeconomic calendars, and sentiment feeds."""
    __tablename__ = "information_source_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    source_id = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    category = Column(String(32), default="NEWS", nullable=False)  # NEWS, MACRO, SENTIMENT, INSTITUTIONAL, REGULATORY
    source_type = Column(String(32), default="RSS", nullable=False)  # RSS, REST_API, WEBHOOK, DATASET
    base_url = Column(String(256), nullable=False)
    rss_feed_url = Column(String(256), nullable=True)
    credential_ref_id = Column(String(36), ForeignKey("credential_references.id"), nullable=True)
    country = Column(String(8), default="GLOBAL", nullable=False)
    language = Column(String(8), default="en", nullable=False)
    target_markets_json = Column(Text, default='["FOREX", "EQUITIES", "CRYPTO"]', nullable=False)
    target_assets_json = Column(Text, default='[]', nullable=False)
    credibility_weight = Column(Float, default=0.85, nullable=False)
    polling_interval_sec = Column(Integer, default=60, nullable=False)
    is_paid = Column(Boolean, default=False, nullable=False)
    expected_price_monthly = Column(Float, default=0.0, nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    status = Column(String(32), default="CONNECTED", nullable=False)
    last_polled_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class BrokerConnectionRecord(Base):
    """Configurable broker connections and sandbox accounts."""
    __tablename__ = "broker_connection_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    broker_id = Column(String(64), unique=True, index=True, nullable=False)  # alpaca_paper, binance_testnet, mt5_demo
    name = Column(String(128), nullable=False)
    broker_type = Column(String(64), nullable=False)  # ALPACA, BINANCE, METATRADER_5, INTERACTIVE_BROKERS, SIMULATOR
    environment = Column(String(32), default="PAPER", nullable=False)  # PAPER, SANDBOX, TESTNET, DEMO, LIVE
    api_endpoint = Column(String(256), nullable=False)
    ws_endpoint = Column(String(256), nullable=True)
    credential_ref_id = Column(String(36), ForeignKey("credential_references.id"), nullable=True)
    account_number = Column(String(64), nullable=True)
    enabled_markets_json = Column(Text, default='["EQUITIES", "FOREX", "CRYPTO"]', nullable=False)
    max_position_size_usd = Column(Float, default=10000.0, nullable=False)
    max_daily_loss_usd = Column(Float, default=500.0, nullable=False)
    rate_limit_per_min = Column(Integer, default=60, nullable=False)
    reconciliation_interval_sec = Column(Integer, default=30, nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    is_live_permitted = Column(Boolean, default=False, nullable=False)  # Hard-locked to False
    status = Column(String(32), default="CONNECTED", nullable=False)
    last_reconciled_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class ServerNodeRecord(Base):
    """Configurable VPS server nodes and infrastructure hosts."""
    __tablename__ = "server_node_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    server_id = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    environment = Column(String(32), default="PRODUCTION", nullable=False)  # DEVELOPMENT, STAGING, PRODUCTION
    host_ip = Column(String(128), nullable=False)
    ssh_port = Column(Integer, default=22, nullable=False)
    auth_type = Column(String(32), default="SSH_KEY", nullable=False)
    credential_ref_id = Column(String(36), ForeignKey("credential_references.id"), nullable=True)
    health_endpoint_url = Column(String(256), nullable=True)
    app_domain = Column(String(128), default="alphatrading305.vercel.app", nullable=True)
    api_domain = Column(String(128), default="api.alphatrading305.com", nullable=True)
    labels_json = Column(Text, default='["PRIMARY", "API_HOST", "DOCKER"]', nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    status = Column(String(32), default="ONLINE", nullable=False)
    cpu_usage_pct = Column(Float, default=12.4, nullable=False)
    ram_usage_pct = Column(Float, default=38.2, nullable=False)
    disk_usage_pct = Column(Float, default=24.1, nullable=False)
    last_heartbeat_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class AppEndpointConfigRecord(Base):
    """Configurable website, API, WebSocket, and Webhook endpoints."""
    __tablename__ = "app_endpoint_config_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    environment = Column(String(32), default="PRODUCTION", nullable=False)
    frontend_url = Column(String(256), default="https://alphatrading305.vercel.app", nullable=False)
    api_url = Column(String(256), default="https://api.alphatrading305.com", nullable=False)
    ws_url = Column(String(256), default="wss://api.alphatrading305.com/ws", nullable=False)
    oauth_callback_url = Column(String(256), default="https://alphatrading305.vercel.app/api/auth/callback", nullable=False)
    webhook_base_url = Column(String(256), default="https://api.alphatrading305.com/api/v1/webhooks", nullable=False)
    internal_docker_api_url = Column(String(256), default="http://alpha305-api:8000", nullable=False)
    public_api_url = Column(String(256), default="https://api.alphatrading305.com", nullable=False)
    cors_origins_json = Column(Text, default='["https://alphatrading305.vercel.app", "https://alpha-trading-305.vercel.app", "http://localhost:3000"]', nullable=False)
    cookie_domain = Column(String(128), default="alphatrading305.com", nullable=True)
    health_endpoint = Column(String(128), default="/health", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class StrategyRecord(Base):
    """Configurable algorithmic and AI-hybrid trading strategies."""
    __tablename__ = "strategy_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    strategy_code = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    market_type = Column(String(32), default="FOREX", nullable=False)
    symbols_json = Column(Text, default='["EUR/USD", "GBP/USD"]', nullable=False)
    timeframe = Column(String(16), default="1h", nullable=False)
    indicators_json = Column(Text, default='["RSI_14", "EMA_50", "EMA_200", "ATR_14"]', nullable=False)
    entry_rules_json = Column(Text, default='{"min_score": 75.0, "require_consensus": true}', nullable=False)
    exit_rules_json = Column(Text, default='{"trailing_stop_atr": 1.5, "take_profit_atr": 3.0}', nullable=False)
    position_sizing_method = Column(String(32), default="KELLY_FRACTIONAL", nullable=False)
    max_open_positions = Column(Integer, default=3, nullable=False)
    stop_loss_rule_json = Column(Text, default='{"type": "ATR_MULTIPLE", "value": 1.5}', nullable=False)
    take_profit_rule_json = Column(Text, default='{"type": "RISK_REWARD", "value": 2.5}', nullable=False)
    trading_sessions_json = Column(Text, default='["LONDON", "NEW_YORK"]', nullable=False)
    is_paper_only = Column(Boolean, default=True, nullable=False)
    ai_workflow_id = Column(String(64), nullable=True)
    data_sources_json = Column(Text, default='[]', nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    schedule_cron = Column(String(64), default="*/5 * * * *", nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class RiskProfileRecord(Base):
    """Configurable institutional risk profiles and limits."""
    __tablename__ = "risk_profile_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    profile_code = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    max_capital_usd = Column(Float, default=100000.0, nullable=False)
    max_position_size_usd = Column(Float, default=5000.0, nullable=False)
    max_daily_loss_usd = Column(Float, default=250.0, nullable=False)
    max_drawdown_pct = Column(Float, default=4.0, nullable=False)
    max_leverage = Column(Float, default=1.0, nullable=False)
    max_concurrent_positions = Column(Integer, default=5, nullable=False)
    max_correlated_exposure_pct = Column(Float, default=25.0, nullable=False)
    max_orders_per_minute = Column(Integer, default=10, nullable=False)
    stale_data_threshold_sec = Column(Integer, default=60, nullable=False)
    min_ai_confidence = Column(Float, default=0.70, nullable=False)
    emergency_shutdown_rules_json = Column(Text, default='{"consecutive_losses": 3, "drawdown_trigger_pct": 5.0}', nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class UserDashboardLayoutRecord(Base):
    """Persisted customizable dashboard layouts per operator."""
    __tablename__ = "user_dashboard_layout_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    layout_name = Column(String(64), default="Default Institutional Layout", nullable=False)
    widgets_json = Column(
        Text,
        default='["SYSTEM_HEALTH", "WORKER_HEALTH", "BROKER_STATUS", "MARKET_STATUS", "AI_PROVIDERS", "AI_COST", "OPEN_POSITIONS", "RECENT_ORDERS", "RISK_EVENTS", "MODEL_CONSENSUS"]',
        nullable=False,
    )
    is_default = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class FirstRunSetupStateRecord(Base):
    """Interactive 13-step setup onboarding progression state."""
    __tablename__ = "first_run_setup_state_records"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    completed_steps_json = Column(Text, default='[1, 2]', nullable=False)  # Steps 1 & 2 completed by default
    current_step = Column(Integer, default=3, nullable=False)
    is_completed = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


# ==============================================================================
# 9. PRODUCTION INFRASTRUCTURE & VPS MODELS
# ==============================================================================

class InfrastructureServerRecord(Base):
    """Persistent server records for production VPS and cloud compute nodes."""
    __tablename__ = "infrastructure_servers"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    display_name = Column(String(128), nullable=False)
    provider = Column(String(64), default="OVHcloud", nullable=False)
    vps_provider_name = Column(String(128), nullable=True)
    ipv4 = Column(String(45), nullable=False, index=True)
    ipv6 = Column(String(64), nullable=True)
    ssh_username = Column(String(64), default="ubuntu", nullable=False)
    ssh_port = Column(Integer, default=22, nullable=False)
    environment = Column(String(32), default="PRODUCTION", nullable=False)  # PRODUCTION | STAGING | DEVELOPMENT
    datacenter = Column(String(64), default="OVH US East", nullable=False)
    detected_os = Column(String(128), nullable=True)
    kernel = Column(String(128), nullable=True)
    arch = Column(String(32), default="x86_64", nullable=False)
    cpu_count = Column(Integer, default=0, nullable=False)
    ram_total_mb = Column(Integer, default=0, nullable=False)
    disk_total_gb = Column(Integer, default=0, nullable=False)
    docker_version = Column(String(64), nullable=True)
    connection_status = Column(
        String(32),
        default="NOT_CONFIGURED",
        nullable=False,
    )  # NOT_CONFIGURED | SSH_ACCESS_MISSING | CONNECTION_PENDING | CONNECTED | HOST_KEY_CHANGED | DEPLOYMENT_PENDING | DEPLOYING | DEPLOYED | UNHEALTHY | OFFLINE
    deployment_status = Column(String(32), default="NOT_DEPLOYED", nullable=False)
    host_key_fingerprint = Column(String(128), nullable=True)
    credential_ref_id = Column(String(36), nullable=True)
    last_connection_at = Column(DateTime(timezone=True), nullable=True)
    last_health_check_at = Column(DateTime(timezone=True), nullable=True)
    last_backup_at = Column(DateTime(timezone=True), nullable=True)
    last_deployment_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    is_enabled = Column(Boolean, default=True, nullable=False)
    created_by = Column(String(64), default="admin305", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    credentials = relationship("InfrastructureCredentialRecord", back_populates="server", cascade="all, delete-orphan")
    health_checks = relationship("InfrastructureHealthCheckRecord", back_populates="server", cascade="all, delete-orphan")
    deployments = relationship("InfrastructureDeploymentRecord", back_populates="server", cascade="all, delete-orphan")


class InfrastructureCredentialRecord(Base):
    """Encrypted credential vault references for VPS SSH access."""
    __tablename__ = "infrastructure_credentials"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    server_id = Column(String(36), ForeignKey("infrastructure_servers.id"), nullable=True)
    name = Column(String(128), nullable=False)
    credential_type = Column(String(32), default="SSH_KEY", nullable=False)  # SSH_KEY | PASSWORD
    encrypted_secret_ref = Column(String(128), nullable=False)  # Vault reference key ID
    public_key_text = Column(Text, nullable=True)  # OpenSSH public key format
    fingerprint_sha256 = Column(String(128), nullable=True)  # SHA256:...
    is_active = Column(Boolean, default=True, nullable=False)
    created_by = Column(String(64), default="admin305", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    rotated_at = Column(DateTime(timezone=True), nullable=True)

    server = relationship("InfrastructureServerRecord", back_populates="credentials")


class InfrastructureHealthCheckRecord(Base):
    """Periodic and on-demand telemetry & health checks for infrastructure servers."""
    __tablename__ = "infrastructure_health_checks"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    server_id = Column(String(36), ForeignKey("infrastructure_servers.id"), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    cpu_usage_pct = Column(Float, default=0.0, nullable=False)
    ram_used_mb = Column(Integer, default=0, nullable=False)
    ram_total_mb = Column(Integer, default=0, nullable=False)
    disk_used_gb = Column(Float, default=0.0, nullable=False)
    disk_total_gb = Column(Float, default=0.0, nullable=False)
    uptime_seconds = Column(Integer, default=0, nullable=False)
    load_average = Column(String(64), default="0.0, 0.0, 0.0", nullable=False)
    docker_state = Column(String(32), default="UNKNOWN", nullable=False)
    service_states_json = Column(Text, default="{}", nullable=False)
    network_status = Column(String(32), default="ONLINE", nullable=False)
    failure_reason = Column(Text, nullable=True)

    server = relationship("InfrastructureServerRecord", back_populates="health_checks")


class InfrastructureDeploymentRecord(Base):
    """Immutable audit trail for production application deployments to VPS."""
    __tablename__ = "infrastructure_deployments"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    deployment_code = Column(String(64), default=generate_uuid, unique=True, index=True)
    server_id = Column(String(36), ForeignKey("infrastructure_servers.id"), nullable=False, index=True)
    git_commit_sha = Column(String(64), nullable=False)
    branch = Column(String(64), default="develop", nullable=False)
    started_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    finished_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(32), default="PENDING", nullable=False)  # PENDING | RUNNING | COMPLETED | FAILED | ROLLED_BACK
    container_digests_json = Column(Text, default="{}", nullable=False)
    migration_result = Column(String(64), default="SUCCESS", nullable=False)
    health_check_result = Column(String(64), default="HEALTHY", nullable=False)
    rollback_target_sha = Column(String(64), nullable=True)
    operator_username = Column(String(64), default="admin305", nullable=False)
    failure_log_summary = Column(Text, nullable=True)

    server = relationship("InfrastructureServerRecord", back_populates="deployments")


class AgentPromptVersionRecord(Base):
    """Authoritative Versioned System Prompt Ledger for the 166-Agent Swarm."""
    __tablename__ = "agent_prompt_versions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    agent_number = Column(Integer, index=True, nullable=False)  # 1 to 166
    agent_code = Column(String(32), index=True, nullable=False)  # e.g. FX-MAC-001
    department = Column(String(32), index=True, nullable=False)  # FOREX, CRYPTO, etc.
    role = Column(String(64), nullable=False)  # Macro Analysis, etc.
    layer = Column(String(32), default="SIGNAL_ANALYSIS", nullable=False)
    version_number = Column(Integer, default=1, nullable=False)
    system_prompt = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    change_summary = Column(String(256), default="Initial baseline prompt", nullable=False)
    created_by = Column(String(64), default="SYSTEM_INITIALIZER", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class BrokerAccountRecord(Base):
    """Institutional Broker Account Registry with Explicit Environment."""
    __tablename__ = "broker_accounts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    account_id = Column(String(64), unique=True, index=True, nullable=False)
    account_name = Column(String(128), nullable=False)
    provider = Column(String(32), index=True, nullable=False)  # binance, mt5, oanda, ibkr, alpaca
    environment = Column(String(32), nullable=False)  # LIVE | DEMO | PAPER | TESTNET | SANDBOX
    currency = Column(String(8), default="USD", nullable=False)
    balance = Column(Float, default=0.0, nullable=False)
    available_balance = Column(Float, default=0.0, nullable=False)
    equity = Column(Float, default=0.0, nullable=False)
    margin_used = Column(Float, default=0.0, nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    is_authenticated = Column(Boolean, default=False, nullable=False)
    status = Column(String(32), default="NOT_CONFIGURED", nullable=False)  # NOT_CONFIGURED | CREDENTIALS_STORED | AUTHENTICATION_FAILED | CONNECTED | LIVE_READY | LIVE_ACTIVE | STANDBY_OFFLINE | DISABLED | ERROR
    trading_permission = Column(String(32), default="TRADE_ENABLED", nullable=False)
    api_restrictions = Column(JSON, default=dict, nullable=False)
    security_warning = Column(String(256), nullable=True)
    assigned_agents = Column(JSON, default=list, nullable=False)
    live_activated_at = Column(DateTime(timezone=True), nullable=True)
    live_activated_by = Column(String(64), nullable=True)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)
    latency_ms = Column(Float, default=0.0, nullable=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
