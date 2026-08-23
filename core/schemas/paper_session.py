"""Alpha Trading 305 - Paper Trading Session & Telemetry Schemas.

Defines schemas for:
- Paper Trading Sessions
- Strategy Health Metrics
- AI Agent Swarm Health Metrics
- Risk & Telemetry Snapshots (VaR, CVaR, Drawdown, Sharpe, Sortino, Calmar)
- Daily End-of-Day (EOD) Reports
- Operator Control Actions
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class PaperSessionStatus(str, Enum):
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    HALTED_RISK = "HALTED_RISK"
    HALTED_KILL_SWITCH = "HALTED_KILL_SWITCH"


class StrategyHealthRecord(BaseModel):
    """Detailed performance and risk tracking for a specific quant strategy."""
    strategy_id: str
    trades_count: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    total_pnl: float = 0.0
    total_pnl_pct: float = 0.0
    win_rate_pct: float = 0.0
    profit_factor: float = 1.0
    max_drawdown_pct: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    avg_holding_period_minutes: float = 0.0
    total_slippage_usd: float = 0.0
    avg_slippage_bps: float = 0.0
    regime_breakdown: Dict[str, int] = Field(default_factory=dict)
    is_active: bool = True
    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AIAgentHealthRecord(BaseModel):
    """Execution telemetry and reliability metrics for a swarm agent."""
    role: str
    total_invocations: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    avg_latency_ms: float = 0.0
    avg_conviction: float = 0.0
    disagreement_rate_pct: float = 0.0
    proposals_generated: int = 0
    proposals_approved_by_risk: int = 0
    proposals_vetoed_by_risk: int = 0
    last_signal: Optional[str] = None
    last_active: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class DailyReport(BaseModel):
    """End-of-Day (EOD) audit report."""
    report_id: str
    date: str
    starting_equity: float
    ending_equity: float
    daily_pnl: float
    daily_pnl_pct: float
    cumulative_pnl: float
    cumulative_return_pct: float
    trades_count: int
    winning_trades: int
    losing_trades: int
    win_rate_pct: float
    profit_factor: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    max_drawdown_pct: float
    value_at_risk_95_usd: float
    cvar_expected_shortfall_usd: float
    risk_vetoes_count: int
    reconciliation_mismatches_count: int
    broker_errors_count: int
    data_outage_events: int
    regime_distribution: Dict[str, int]
    top_forensic_mistakes: List[str]
    system_uptime_pct: float
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class SessionTelemetry(BaseModel):
    """Real-time financial and risk telemetry snapshot."""
    session_id: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    total_equity: float
    cash_balance: float
    margin_used: float
    margin_available: float
    realized_pnl: float
    unrealized_pnl: float
    total_pnl: float
    total_return_pct: float
    max_drawdown_pct: float
    daily_drawdown_pct: float
    gross_exposure_usd: float
    net_exposure_usd: float
    gross_leverage: float
    value_at_risk_95_usd: float
    cvar_expected_shortfall_usd: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    profit_factor: float
    win_rate_pct: float
    trades_executed: int
    risk_vetoes: int
    reconciliation_mismatches: int
    entropy_consensus_avg: float
