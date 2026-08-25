"""Alpha Trading 305 - Standardized Risk Evaluation & Configuration Schemas."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, Field


class RiskDecision(str, Enum):
    """Deterministic Pre-Trade Risk Engine decision outcomes."""
    APPROVE = "APPROVE"  # Trade approved exactly as proposed
    REJECT = "REJECT"    # Trade rejected due to hard risk violation
    ADJUST = "ADJUST"    # Trade approved with mathematically clamped size to adhere to limits


class RiskCheckName(str, Enum):
    """Enumeration of the 10 mandatory deterministic risk checks."""
    MASTER_KILL_SWITCH = "MASTER_KILL_SWITCH"
    DAILY_DRAWDOWN_LIMIT = "DAILY_DRAWDOWN_LIMIT"
    GROSS_LEVERAGE_CAP = "GROSS_LEVERAGE_CAP"
    POSITION_CONCENTRATION_LIMIT = "POSITION_CONCENTRATION_LIMIT"
    EXPOSURE_LIMITS = "EXPOSURE_LIMITS"
    POSITION_SIZE_ADV_LIMIT = "POSITION_SIZE_ADV_LIMIT"
    ORDER_VALIDATION = "ORDER_VALIDATION"
    STRATEGY_AUTHORIZATION = "STRATEGY_AUTHORIZATION"
    ACCOUNT_SOLVENCY_STATUS = "ACCOUNT_SOLVENCY_STATUS"
    TRADING_SESSION_RESTRICTION = "TRADING_SESSION_RESTRICTION"


class RiskConfiguration(BaseModel):
    """Deterministic risk limits configuration."""
    max_daily_drawdown_pct: float = Field(default=0.04, description="Max daily drawdown before halt (e.g. 4%)")
    max_total_drawdown_pct: float = Field(default=0.12, description="Max peak-to-trough portfolio drawdown (e.g. 12%)")
    max_gross_leverage: float = Field(default=2.0, description="Max total portfolio gross leverage (e.g. 2.0x)")
    max_single_position_pct: float = Field(default=0.10, description="Max single asset allocation of total NAV (e.g. 10%)")
    max_forex_exposure_pct: float = Field(default=0.30, description="Max aggregate forex allocation of total NAV (e.g. 30%)")
    max_stocks_exposure_pct: float = Field(default=1.0, description="Max aggregate stock allocation of total NAV (e.g. 100% default)")
    max_crypto_exposure_pct: float = Field(default=0.25, description="Max aggregate crypto allocation of total NAV (e.g. 25%)")
    max_sector_exposure_pct: float = Field(default=0.35, description="Max single sector allocation of total NAV (e.g. 35%)")
    max_order_adv_pct: float = Field(default=0.02, description="Max order size as percentage of 20-day ADV (e.g. 2%)")
    max_order_dollar_value: float = Field(default=50000.0, description="Absolute ceiling on a single order size in USD")
    max_forex_single_position: float = Field(default=50000.0, description="Max single position size in USD for Forex")
    max_forex_leverage: float = Field(default=50.0, description="Max leverage for Forex")
    forex_enabled: bool = Field(default=True, description="Whether Forex asset class is enabled")
    stocks_enabled: bool = Field(default=True, description="Whether Stocks asset class is enabled")
    crypto_enabled: bool = Field(default=True, description="Whether Crypto asset class is enabled")
    require_stop_loss: bool = Field(default=False, description="Whether an explicit stop-loss is mandatory")
    allowed_asset_classes: List[str] = Field(default_factory=lambda: ["EQUITY", "ETF", "CRYPTO", "FX", "FOREX", "COMMODITY"])
    authorized_strategies: List[str] = Field(default_factory=lambda: ["*"])  # * means all registered strategies



class PositionState(BaseModel):
    """Snapshot of an active portfolio position."""
    symbol: str
    asset_class: str = "EQUITY"
    sector: Optional[str] = None
    side: str = "LONG"
    quantity: float
    entry_price: float
    current_price: float
    market_value: float = 0.0
    unrealized_pnl: float = 0.0


class PortfolioState(BaseModel):
    """Real-time financial state of the trading account."""
    account_id: str = "acc-main-default"
    account_status: str = "ACTIVE"  # ACTIVE | FROZEN | RESTRICTED | SUSPENDED
    currency: str = "USD"
    cash_balance: float = 100000.0
    total_equity: float = 100000.0
    margin_available: float = 100000.0
    margin_used: float = 0.0
    gross_leverage: float = 0.0
    daily_pnl_pct: float = 0.0
    peak_to_trough_drawdown_pct: float = 0.0
    positions: Dict[str, PositionState] = Field(default_factory=dict)
    open_orders_count: int = 0


class RiskEvaluationResult(BaseModel):
    """Deterministic Pre-Trade Risk Engine evaluation result."""
    evaluation_id: str = Field(default_factory=lambda: f"reval-{uuid.uuid4().hex[:12]}")
    proposal_id: str
    symbol: str
    decision: RiskDecision
    proposed_quantity: float
    approved_quantity: float
    executed_price_estimate: float
    passed_checks: List[str] = Field(default_factory=list)
    failed_checks: List[str] = Field(default_factory=list)
    adjusted_checks: List[str] = Field(default_factory=list)
    reasons: List[str] = Field(default_factory=list)
    portfolio_metrics: Dict[str, Any] = Field(default_factory=dict)
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
