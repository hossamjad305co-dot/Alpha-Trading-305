"""Alpha Trading 305 - Trading Velocity, Execution Policy, and Configuration Risk Schemas."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class TradingTempo(str, Enum):
    """Selectable trading velocity operating profiles."""
    CONSERVATIVE = "CONSERVATIVE"
    BALANCED = "BALANCED"
    ACTIVE = "ACTIVE"
    AGGRESSIVE = "AGGRESSIVE"
    CUSTOM = "CUSTOM"


class AssetClassVelocityConfig(BaseModel):
    """Asset-class specific trading velocity limits."""
    asset_class: str  # FOREX, EQUITIES, ETFS, CRYPTO, COMMODITIES
    enabled: bool = True
    max_concurrent_positions: int = Field(default=5, ge=1, le=50)
    max_trades_per_hour: int = Field(default=4, ge=0, le=50)
    max_trades_per_day: int = Field(default=15, ge=0, le=200)
    max_capital_allocation_pct: float = Field(default=0.30, ge=0.0, le=1.0)
    min_confidence_pct: float = Field(default=70.0, ge=50.0, le=100.0)
    session_restrictions: List[str] = Field(default_factory=lambda: ["LONDON", "NEW_YORK"])


class TradingVelocityConfig(BaseModel):
    """Comprehensive Trading Velocity & Execution Policy Configuration."""
    tempo: TradingTempo = Field(default=TradingTempo.BALANCED)
    max_concurrent_positions: int = Field(default=20, ge=1, le=100, description="Max simultaneously open positions")
    max_concurrent_orders: int = Field(default=10, ge=1, le=50, description="Max active pending orders")
    max_trades_per_hour: int = Field(default=25, ge=0, le=100, description="Max new trades entered per hour")
    max_trades_per_day: int = Field(default=100, ge=0, le=500, description="Max new trades entered per day (Hard Maximum - NOT a quota)")
    is_hard_ceiling_only: bool = Field(default=True, description="Strict invariant: 100/day is a ceiling, not a trade quota")
    min_entry_interval_sec: int = Field(default=60, ge=0, le=3600, description="Minimum seconds between trade entries")
    min_ai_confidence_pct: float = Field(default=70.0, ge=50.0, le=100.0, description="Minimum AI confidence required")
    min_expected_risk_reward: float = Field(default=1.80, ge=1.0, le=10.0, description="Minimum expected risk/reward")
    max_active_capital_deployment_pct: float = Field(default=60.0, ge=5.0, le=100.0, description="Max active capital deployed %")
    max_portfolio_exposure_pct: float = Field(default=55.0, ge=5.0, le=100.0, description="Max aggregate portfolio exposure %")
    daily_loss_limit_pct: float = Field(default=1.5, ge=0.1, le=10.0, description="Max daily drawdown before Daily Loss Lock (1.5%)")
    daily_loss_limit_usd: float = Field(default=6.0, ge=0.5, le=100.0, description="Max daily dollar loss ($6.00 on $400 capital)")
    
    # Asset-class specific controls
    asset_limits: Dict[str, AssetClassVelocityConfig] = Field(
        default_factory=lambda: {
            "FOREX": AssetClassVelocityConfig(asset_class="FOREX", enabled=True, max_concurrent_positions=8, max_trades_per_hour=6, max_trades_per_day=20, max_capital_allocation_pct=0.35, min_confidence_pct=68.0),
            "EQUITIES": AssetClassVelocityConfig(asset_class="EQUITIES", enabled=True, max_concurrent_positions=10, max_trades_per_hour=6, max_trades_per_day=20, max_capital_allocation_pct=0.40, min_confidence_pct=72.0),
            "ETFS": AssetClassVelocityConfig(asset_class="ETFS", enabled=True, max_concurrent_positions=5, max_trades_per_hour=3, max_trades_per_day=10, max_capital_allocation_pct=0.25, min_confidence_pct=75.0),
            "CRYPTO": AssetClassVelocityConfig(asset_class="CRYPTO", enabled=True, max_concurrent_positions=4, max_trades_per_hour=4, max_trades_per_day=12, max_capital_allocation_pct=0.15, min_confidence_pct=78.0),
            "COMMODITIES": AssetClassVelocityConfig(asset_class="COMMODITIES", enabled=False, max_concurrent_positions=2, max_trades_per_hour=2, max_trades_per_day=6, max_capital_allocation_pct=0.10, min_confidence_pct=80.0),
        }
    )

    @field_validator("max_active_capital_deployment_pct", "max_portfolio_exposure_pct")
    def validate_pct_bounds(cls, v):
        if v < 0.0 or v > 100.0:
            raise ValueError("Percentage must be between 0.0 and 100.0")
        return v


TEMPO_PRESETS: Dict[TradingTempo, Dict[str, Any]] = {
    TradingTempo.CONSERVATIVE: {
        "tempo": TradingTempo.CONSERVATIVE,
        "max_concurrent_positions": 8,
        "max_concurrent_orders": 4,
        "max_trades_per_hour": 4,
        "max_trades_per_day": 12,
        "min_entry_interval_sec": 300,
        "min_ai_confidence_pct": 82.0,
        "min_expected_risk_reward": 2.20,
        "max_active_capital_deployment_pct": 35.0,
        "max_portfolio_exposure_pct": 30.0,
    },
    TradingTempo.BALANCED: {
        "tempo": TradingTempo.BALANCED,
        "max_concurrent_positions": 15,
        "max_concurrent_orders": 8,
        "max_trades_per_hour": 8,
        "max_trades_per_day": 25,
        "min_entry_interval_sec": 120,
        "min_ai_confidence_pct": 74.0,
        "min_expected_risk_reward": 1.90,
        "max_active_capital_deployment_pct": 50.0,
        "max_portfolio_exposure_pct": 45.0,
    },
    TradingTempo.ACTIVE: {
        "tempo": TradingTempo.ACTIVE,
        "max_concurrent_positions": 25,
        "max_concurrent_orders": 12,
        "max_trades_per_hour": 15,
        "max_trades_per_day": 50,
        "min_entry_interval_sec": 45,
        "min_ai_confidence_pct": 68.0,
        "min_expected_risk_reward": 1.70,
        "max_active_capital_deployment_pct": 70.0,
        "max_portfolio_exposure_pct": 65.0,
    },
    TradingTempo.AGGRESSIVE: {
        "tempo": TradingTempo.AGGRESSIVE,
        "max_concurrent_positions": 40,
        "max_concurrent_orders": 20,
        "max_trades_per_hour": 30,
        "max_trades_per_day": 100,
        "min_entry_interval_sec": 15,
        "min_ai_confidence_pct": 62.0,
        "min_expected_risk_reward": 1.50,
        "max_active_capital_deployment_pct": 85.0,
        "max_portfolio_exposure_pct": 80.0,
    },
}


class ConfigurationRiskLevel(str, Enum):
    """Configuration Risk Categorization Levels."""
    LOW = "LOW"            # 0 - 24
    MODERATE = "MODERATE"  # 25 - 49
    HIGH = "HIGH"          # 50 - 74
    EXTREME = "EXTREME"    # 75 - 100


class ConfigurationRiskDriver(BaseModel):
    """Individual driver contributing to configuration risk score."""
    name: str
    category: str
    points: float
    max_points: float
    value_display: str
    assessment: str


class ConfigurationRiskReport(BaseModel):
    """Comprehensive Configuration Risk Assessment Report."""
    score: float = Field(..., ge=0.0, le=100.0, description="Deterministic risk score (0-100)")
    level: ConfigurationRiskLevel
    summary: str
    drivers: List[ConfigurationRiskDriver]
    requires_warning: bool
    requires_step_up_auth: bool
    calculated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class OpportunityFlowFunnel(BaseModel):
    """Real-time opportunity conversion funnel telemetry."""
    scanned_count: int = 0
    qualified_count: int = 0
    rejected_count: int = 0
    ai_analyzed_count: int = 0
    risk_approved_count: int = 0
    executed_count: int = 0
    qualification_rate_pct: float = 0.0
    execution_rate_pct: float = 0.0
    rejection_rate_pct: float = 0.0
    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

