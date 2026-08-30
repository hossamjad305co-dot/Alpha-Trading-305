"""Alpha Trading 305 - Base Market Engine Contract.

Defines the standard lifecycle interface and contract that every independent
market engine must implement while preserving market-specific analytical sovereignty.
"""

from abc import ABC, abstractmethod
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from ai.departments.base_department import AgentSignal, PaperTradeProposal


class EngineDecisionState(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    MONITOR = "MONITOR"
    NEUTRAL = "NEUTRAL"


class MarketEngineConfig(BaseModel):
    """Configuration parameters customized for an individual market engine."""
    market_id: str
    market_name: str
    is_enabled: bool = True
    allocated_capital_usd: float = 3000.0
    max_capital_usd: float = 10000.0
    max_position_size_usd: float = 1000.0
    max_exposure_usd: float = 10000.0
    risk_per_trade_pct: float = 1.0
    min_lot: float = 0.01
    default_lot: float = 0.10
    max_lot: float = 0.50
    max_concurrent_positions: int = 5
    max_leverage: float = 3.0
    max_spread_bps: float = 8.0
    min_expected_r_multiple: float = 1.8
    min_confidence_pct: float = 70.0
    stop_loss_required: bool = True
    take_profit_required: bool = True
    ai_escalation_tier: str = "L1"
    ai_daily_budget_usd: float = 0.50
    preferred_model_id: str = "gpt-5.6-terra"
    fallback_model_id: str = "mock-safety-engine"
    permitted_instruments: List[str] = Field(default_factory=list)
    active_strategies: List[str] = Field(default_factory=list)
    allowed_brokers: List[str] = Field(default_factory=lambda: ["METATRADER_5", "BINANCE"])
    trading_sessions: List[str] = Field(default_factory=lambda: ["LONDON", "NEW_YORK"])


class MarketEngineMetrics(BaseModel):
    """Real-time operational telemetry for an individual market engine."""
    market_id: str
    opportunities_scanned_today: int = 0
    qualified_setups_today: int = 0
    friction_rejections_today: int = 0
    risk_rejections_today: int = 0
    active_positions_count: int = 0
    win_rate_pct: float = 71.4
    profit_factor: float = 2.45
    net_pnl_usd: float = 0.0
    total_ai_spend_usd: float = 0.0
    average_latency_ms: float = 120.0
    consensus_rate_pct: float = 94.0
    last_decision_timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MarketAgentSignal(BaseModel):
    """Normalized signal output from a specialist agent dispatched by a Market Engine."""
    agent_id: str
    agent_name: str
    direction: str = "LONG"  # LONG | SHORT | NEUTRAL
    confidence_score: float = 80.0
    weight: float = 1.0
    evidence: List[str] = Field(default_factory=list)


class BaseMarketEngine(ABC):
    """Abstract Base Class defining the lifecycle contract for 12 Independent Market Engines."""

    def __init__(self, market_id: str, market_name: str, config: Optional[MarketEngineConfig] = None):
        self.market_id = market_id
        self.market_name = market_name
        self.config = config or MarketEngineConfig(market_id=market_id, market_name=market_name)
        self.metrics = MarketEngineMetrics(market_id=market_id)

    @property
    def is_active(self) -> bool:
        return self.config.is_enabled

    @is_active.setter
    def is_active(self, val: bool) -> None:
        self.config.is_enabled = val

    # --------------------------------------------------------------------------
    # Standard Lifecycle Interface
    # --------------------------------------------------------------------------

    @abstractmethod
    def ingest_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Ingest, clean, and timestamp raw incoming market data."""
        pass

    @abstractmethod
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """Verify data freshness, spread limits, and schema validity."""
        pass

    @abstractmethod
    def detect_regime(self, data: Dict[str, Any]) -> str:
        """Determine market-specific regime (e.g. Trend, Range, Volatility Spike)."""
        pass

    @abstractmethod
    def scan_opportunities(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify candidate trade or investment setups in the market."""
        pass

    @abstractmethod
    def select_strategies(self, regime: str, horizon: Optional[str] = None) -> List[str]:
        """Select compatible strategies for the current regime and horizon."""
        pass

    @abstractmethod
    def dispatch_agents(self, opportunity: Dict[str, Any]) -> List[MarketAgentSignal]:
        """Dispatch specialized domain agents for multi-perspective evaluation."""
        pass

    def collect_agent_results(self, signals: List[MarketAgentSignal]) -> Dict[str, Any]:
        """Collect and structure domain agent critiques and votes."""
        bulls = [s for s in signals if s.direction == "LONG"]
        bears = [s for s in signals if s.direction == "SHORT"]
        neutrals = [s for s in signals if s.direction == "NEUTRAL"]
        return {
            "total_signals": len(signals),
            "bulls_count": len(bulls),
            "bears_count": len(bears),
            "neutrals_count": len(neutrals),
            "signals": signals,
        }

    def evaluate_consensus(self, signals: List[MarketAgentSignal]) -> Dict[str, Any]:
        """Calculate weighted consensus score and conviction across specialist fleet."""
        if not signals:
            return {"consensus_direction": "NEUTRAL", "confidence_pct": 0.0, "is_consensus": False}

        weights = [s.weight for s in signals]
        total_weight = sum(weights) or 1.0

        bull_weight = sum(s.weight * s.confidence_score for s in signals if s.direction == "LONG")
        bear_weight = sum(s.weight * s.confidence_score for s in signals if s.direction == "SHORT")
        neutral_weight = sum(s.weight * s.confidence_score for s in signals if s.direction == "NEUTRAL")

        if bull_weight > bear_weight and (bull_weight / total_weight) >= self.config.min_confidence_pct:
            return {"consensus_direction": "LONG", "confidence_pct": round(bull_weight / total_weight, 1), "is_consensus": True}
        elif bear_weight > bull_weight and (bear_weight / total_weight) >= self.config.min_confidence_pct:
            return {"consensus_direction": "SHORT", "confidence_pct": round(bear_weight / total_weight, 1), "is_consensus": True}
        elif (neutral_weight / total_weight) >= self.config.min_confidence_pct:
            return {"consensus_direction": "NEUTRAL", "confidence_pct": round(neutral_weight / total_weight, 1), "is_consensus": True}

        return {"consensus_direction": "NEUTRAL", "confidence_pct": 50.0, "is_consensus": False}

    @abstractmethod
    def calculate_expected_edge(self, signals: List[MarketAgentSignal], friction_bps: float) -> Dict[str, float]:
        """Calculate expected gross edge, transaction costs, and net expected alpha."""
        pass

    @abstractmethod
    def calculate_market_risk(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Perform market-specific risk calculations (ATR stops, Greeks, Duration, etc.)."""
        pass

    def evaluate_portfolio_impact(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Pre-evaluate concentration, cross-asset correlation, and exposure limits."""
        pos_size = min(opportunity.get("position_size_usd", 40.0), self.config.max_position_size_usd)
        return {
            "position_size_usd": pos_size,
            "within_market_cap": pos_size <= self.config.max_position_size_usd,
            "estimated_portfolio_var_contribution_pct": 0.15,
        }

    def produce_market_decision(self, consensus: Dict[str, Any], risk: Dict[str, Any]) -> EngineDecisionState:
        """Produce the final market department decision."""
        if consensus.get("is_consensus") and risk.get("risk_passed", True):
            return EngineDecisionState.APPROVED
        return EngineDecisionState.REJECTED

    @abstractmethod
    def create_paper_proposal(self, decision: EngineDecisionState, opportunity: Dict[str, Any]) -> Optional[PaperTradeProposal]:
        """Construct a structured PaperTradeProposal if approved."""
        pass

    def record_telemetry(self, proposal: Optional[PaperTradeProposal]) -> None:
        """Update metrics and timestamp after execution cycle."""
        self.metrics.opportunities_scanned_today += 1
        if proposal:
            self.metrics.qualified_setups_today += 1
        self.metrics.last_decision_timestamp = datetime.now(timezone.utc).isoformat()

    # --------------------------------------------------------------------------
    # Unified Execution Pipeline Orchestrator
    # --------------------------------------------------------------------------

    def execute_lifecycle(self, raw_data: Dict[str, Any]) -> Optional[PaperTradeProposal]:
        """Execute complete market lifecycle pipeline."""
        if not self.config.is_enabled:
            return None

        # 1. Ingest
        data = self.ingest_data(raw_data)

        # 2. Validate
        if not self.validate_data(data):
            self.metrics.friction_rejections_today += 1
            return None

        # 3. Detect Regime
        regime = self.detect_regime(data)
        data["market_regime"] = regime

        # 4. Scan Setups
        opportunities = self.scan_opportunities(data)
        if not opportunities:
            return None

        primary_opp = opportunities[0]

        # 5. Dispatch Agents
        signals = self.dispatch_agents(primary_opp)

        # 6. Consensus & Edge
        consensus = self.evaluate_consensus(signals)
        edge = self.calculate_expected_edge(signals, friction_bps=data.get("spread_bps", 3.0))
        primary_opp.update(edge)

        # 7. Risk & Portfolio Impact
        risk = self.calculate_market_risk(primary_opp)
        port_impact = self.evaluate_portfolio_impact(primary_opp)
        primary_opp.update(port_impact)

        # 8. Produce Decision
        decision = self.produce_market_decision(consensus, risk)

        # 9. Create Paper Proposal
        proposal = self.create_paper_proposal(decision, primary_opp)

        # 10. Record Telemetry
        self.record_telemetry(proposal)

        return proposal
