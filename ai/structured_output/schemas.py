"""Alpha Trading 305 - Strict Structured AI Agent Schemas.

All agents MUST emit these Pydantic models. Unstructured or free-form text
is strictly prohibited from entering execution or risk pipelines.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AgentDirection(str, Enum):
    """Trading direction sentiment emitted by an AI agent."""
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"


class AgentRole(str, Enum):
    """Specialized agent roles in the swarm."""
    # 9 Standard Specialist Roles
    MARKET_ANALYST = "MARKET_ANALYST"
    MACRO_ANALYST = "MACRO_ANALYST"
    NEWS_SENTIMENT_ANALYST = "NEWS_SENTIMENT_ANALYST"
    RISK_ANALYST = "RISK_ANALYST"
    PORTFOLIO_ANALYST = "PORTFOLIO_ANALYST"
    TRADING_STRATEGIST = "TRADING_STRATEGIST"
    INVESTMENT_STRATEGIST = "INVESTMENT_STRATEGIST"
    DEVILS_ADVOCATE = "DEVILS_ADVOCATE"
    SUPERVISOR = "SUPERVISOR"
    
    # Backwards-compatible aliases
    MACRO = "MACRO"
    TECHNICAL = "TECHNICAL"
    FUNDAMENTAL = "FUNDAMENTAL"
    SENTIMENT = "SENTIMENT"
    QUANT = "QUANT"
    RISK = "RISK"


class AgentAnalysis(BaseModel):
    """Round 1: Independent Thesis Schema."""
    agent_id: str
    role: AgentRole
    asset: str
    direction: AgentDirection
    score: float = Field(..., ge=0.0, le=100.0, description="Conviction score (0-100)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Statistical confidence (0.0-1.0)")
    thesis: str = Field(..., min_length=10, description="Primary analytical thesis")
    evidence: List[str] = Field(default_factory=list, description="Verifiable data points and catalysts")
    key_risks: List[str] = Field(default_factory=list, description="Downside catalysts and invalidation conditions")
    regime_alignment: str = Field(default="NEUTRAL", description="Regime compatibility assessment")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AgentCritique(BaseModel):
    """Round 2: Adversarial Critique Schema."""
    critique_id: str
    critic_role: AgentRole
    target_agent_id: str
    target_role: AgentRole
    asset: str
    challenged_points: List[str] = Field(..., description="Assumptions or evidence challenged")
    counter_evidence: List[str] = Field(default_factory=list, description="Opposing data points")
    identified_blindspots: List[str] = Field(default_factory=list, description="Unaccounted tail risks")
    severity_score: float = Field(..., ge=0.0, le=10.0, description="Critique severity (0-10)")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class SupervisorSynthesis(BaseModel):
    """Final Supervisor Debate Synthesis Schema."""
    synthesis_id: str
    asset: str
    final_direction: AgentDirection
    consensus_score: float = Field(..., ge=0.0, le=100.0)
    aggregate_confidence: float = Field(..., ge=0.0, le=1.0)
    disagreement_index: float = Field(..., ge=0.0, le=1.0, description="Normalized disagreement dispersion")
    uncertainty_entropy: float = Field(..., ge=0.0, le=2.0, description="Shannon entropy across agent votes")
    primary_thesis: str
    supporting_arguments: List[str]
    identified_contradictions: List[str]
    critical_risks: List[str]
    market_regime: str
    participating_agents: List[str]
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
