"""Alpha Trading 305 - Core Domain Entities & Type Definitions."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AssetClass(str, Enum):
    """Supported asset categories."""
    EQUITY = "EQUITY"
    ETF = "ETF"
    CRYPTO = "CRYPTO"
    FX = "FX"
    COMMODITY = "COMMODITY"


class MarketRegime(str, Enum):
    """Market regime classification."""
    BULL_TRENDING = "BULL_TRENDING"
    BEAR_TRENDING = "BEAR_TRENDING"
    SIDEWAYS_LOW_VOL = "SIDEWAYS_LOW_VOL"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    RISK_ON = "RISK_ON"
    RISK_OFF = "RISK_OFF"


class OrderSide(str, Enum):
    """Order trade direction."""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Supported order execution types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    TAKE_PROFIT = "TAKE_PROFIT"
    TRAILING_STOP = "TRAILING_STOP"


class OrderStatus(str, Enum):
    """Lifecycle state of an order."""
    PENDING = "PENDING"
    SUBMITTED = "SUBMITTED"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class RiskDecision(str, Enum):
    """Deterministic Risk Engine decision outcome."""
    APPROVE = "APPROVE"
    REDUCE = "REDUCE"
    BLOCK = "BLOCK"


class AgentRole(str, Enum):
    """Specialized AI Agent personas."""
    MACRO = "Macro Analyst"
    FUNDAMENTAL = "Fundamental Analyst"
    TECHNICAL = "Technical Analyst"
    NEWS = "News Analyst"
    SENTIMENT = "Sentiment Analyst"
    QUANT = "Quant Analyst"
    RISK = "Risk Analyst"
    RESEARCHER = "Research Manager"
    TRADER = "Trader Decision Agent"
    PORTFOLIO = "Portfolio Manager"


class StructuredAgentOutput(BaseModel):
    """Standardized structured output required from all AI research agents."""
    agent: str = Field(..., description="Name/role of the agent")
    asset: str = Field(..., description="Asset symbol (e.g. AAPL, BTC/USDT)")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO timestamp of analysis",
    )
    thesis: str = Field(..., description="Core analytical thesis")
    bull_case: str = Field(..., description="Key drivers for upside case")
    bear_case: str = Field(..., description="Key drivers for downside risk")
    evidence: List[str] = Field(default_factory=list, description="Verifiable data evidence points")
    score: float = Field(..., ge=0.0, le=100.0, description="Conviction score from 0 (extreme bearish) to 100 (extreme bullish)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Statistical or model confidence from 0.0 to 1.0")
    risk_flags: List[str] = Field(default_factory=list, description="Identified risk factors and vulnerabilities")
    invalidation_conditions: List[str] = Field(default_factory=list, description="Explicit conditions that void this thesis")


class ConsensusResult(BaseModel):
    """Aggregated consensus decision from multi-agent debate."""
    asset: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    consensus_score: float = Field(..., ge=0.0, le=100.0)
    weighted_confidence: float = Field(..., ge=0.0, le=1.0)
    market_regime: MarketRegime = MarketRegime.SIDEWAYS_LOW_VOL
    recommendation: str = Field(..., description="BUY | SELL | HOLD")
    target_allocation_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    agent_outputs: List[StructuredAgentOutput] = Field(default_factory=list)
    agent_weights: Dict[str, float] = Field(default_factory=dict)
    debate_summary: str = ""
    disagreement_index: float = 0.0


class RiskEvaluation(BaseModel):
    """Deterministic evaluation from the Python Risk Engine."""
    decision: RiskDecision
    proposed_size: float
    approved_size: float
    asset: str
    symbol: Optional[str] = None
    max_allowed_size: float = 0.0
    reasons: List[str] = Field(default_factory=list)
    violated_limits: List[str] = Field(default_factory=list)
    current_portfolio_var_95: float = 0.0
    current_drawdown_pct: float = 0.0
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
