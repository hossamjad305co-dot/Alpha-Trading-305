"""Alpha Trading 305 - Strategy Data Models & 10-Stage Lifecycle.

Defines the strategy specification schema, performance metrics, and rigorous
lifecycle states from initial research to active production paper-trading.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class StrategyLifecycleStatus(str, Enum):
    PROPOSED = "PROPOSED"          # Theoretical concept / hypothesis
    RESEARCH = "RESEARCH"          # In-sample feature exploration & dataset build
    BACKTESTED = "BACKTESTED"      # Historical historical backtesting completed
    WALK_FORWARD = "WALK_FORWARD"  # Multi-window out-of-sample stress testing
    PAPER = "PAPER"                # Live paper simulation with real-time telemetry
    VALIDATED = "VALIDATED"        # Passed minimum Sharpe (> 1.5) and profit hurdle
    APPROVED = "APPROVED"          # Sovereign owner authorized for deployment
    ACTIVE = "ACTIVE"              # Currently executing in paper engine
    UNDER_REVIEW = "UNDER_REVIEW"  # Performance anomaly or regime shift alert
    RETIRED = "RETIRED"            # Deprecated / alpha decayed


class StrategyPerformanceRating(str, Enum):
    OUTPERFORMING = "OUTPERFORMING"# Exceeding Sharpe / Expectancy benchmark
    NORMAL = "NORMAL"              # Operating within expected statistical bounds
    WEAKENING = "WEAKENING"        # Drawdown nearing limit or decay detected
    UNDERPERFORMING = "UNDERPERFORMING"# Breached alpha threshold, queued for review


class StrategyPerformanceStats(BaseModel):
    """Historical and live paper telemetry metrics for a strategy."""
    gross_return_pct: float = 21.95
    net_return_pct: float = 17.0
    sharpe_ratio: float = 2.45
    sortino_ratio: float = 2.85
    max_drawdown_pct: float = 2.8
    profit_factor: float = 2.25
    win_rate_pct: float = 71.4
    expectancy_usd: float = 1.21
    trades_count: int = 14
    ai_cost_usd: float = 0.12
    rating: StrategyPerformanceRating = StrategyPerformanceRating.NORMAL


class StrategyDefinition(BaseModel):
    """Authoritative strategy definition with entry/exit logic and AI routing."""
    strategy_id: str
    name: str
    market: str
    asset_class: str
    horizon: str  # INTRADAY | SWING | LONG_TERM | STRATEGIC
    regime_compatibility: List[str] = Field(default_factory=lambda: ["TRENDING", "BULLISH_MOMENTUM"])
    entry_conditions: List[str] = Field(default_factory=list)
    exit_conditions: List[str] = Field(default_factory=list)
    risk_model: str = "defined_risk_stop"
    expected_gross_edge_pct: float = 0.85
    expected_net_edge_pct: float = 0.65
    transaction_cost_pct: float = 0.20
    historical_stats: StrategyPerformanceStats = Field(default_factory=StrategyPerformanceStats)
    lifecycle_status: StrategyLifecycleStatus = StrategyLifecycleStatus.ACTIVE
    is_enabled: bool = True
    preferred_ai_profiles: List[str] = Field(default_factory=list)
    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
