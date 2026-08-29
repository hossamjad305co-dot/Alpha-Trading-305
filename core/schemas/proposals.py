"""Alpha Trading 305 - Standardized Trade Proposal & Order Schemas."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, Field


class ProposalSide(str, Enum):
    """Direction of the trade proposal."""
    BUY = "BUY"
    SELL = "SELL"


class ProposalOrderType(str, Enum):
    """Supported order execution types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    TAKE_PROFIT = "TAKE_PROFIT"
    TWAP = "TWAP"
    VWAP = "VWAP"


class TimeInForce(str, Enum):
    """Order time in force instructions."""
    GTC = "GTC"  # Good 'til Cancelled
    IOC = "IOC"  # Immediate or Cancel
    FOK = "FOK"  # Fill or Kill
    DAY = "DAY"  # Day order


class TradeProposal(BaseModel):
    """Standardized Trade Proposal emitted by Quantitative / AI Strategies for Pre-Trade Risk Evaluation."""

    proposal_id: str = Field(default_factory=lambda: f"prop-{uuid.uuid4().hex[:12]}", description="Unique proposal identifier")
    strategy_id: str = Field(..., description="Registered strategy identifier (e.g. strat-trend-01)")
    account_id: Optional[str] = Field(default=None, description="Explicit target account identifier e.g. ACC-MT5-001")
    broker_id: Optional[str] = Field(default=None, description="Explicit target broker identifier e.g. MT5, BINANCE")
    environment: Optional[str] = Field(default="DEMO", description="Target environment: DEMO | SANDBOX | LIVE")
    agent_code: Optional[str] = Field(default=None, description="Originating agent code e.g. FX-MAC-001")
    execution_node_id: Optional[str] = Field(default=None, description="Target execution node ID e.g. MT5-WIN-001")
    terminal_session_id: Optional[str] = Field(default=None, description="Target terminal session ID e.g. MT5_SESSION_01")
    symbol: str = Field(..., description="Normalized asset symbol e.g. AAPL, BTC/USDT, EUR/USD")
    asset_class: str = Field(default="EQUITY", description="EQUITY | ETF | CRYPTO | FX | COMMODITY")
    sector: Optional[str] = Field(default=None, description="Asset sector categorization")
    side: ProposalSide = Field(..., description="BUY | SELL")
    order_type: ProposalOrderType = Field(default=ProposalOrderType.MARKET, description="MARKET | LIMIT | STOP_LOSS | etc.")
    quantity: float = Field(..., gt=0.0, description="Requested trade quantity (must be strictly positive)")
    limit_price: Optional[float] = Field(default=None, gt=0.0, description="Limit price if LIMIT order")
    stop_loss_price: Optional[float] = Field(default=None, gt=0.0, description="Mandatory/suggested stop loss trigger price")
    take_profit_price: Optional[float] = Field(default=None, gt=0.0, description="Target profit exit price")
    time_in_force: TimeInForce = Field(default=TimeInForce.GTC)
    expected_return: Optional[float] = Field(default=None, description="Forecasted return e.g. 0.045 for 4.5%")
    expected_risk: Optional[float] = Field(default=None, description="Forecasted downside risk e.g. 0.018 for 1.8%")
    confidence: float = Field(default=0.75, ge=0.0, le=1.0, description="Strategy or consensus confidence score")
    regime: str = Field(default="SIDEWAYS_LOW_VOL", description="Market regime under which signal was generated")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary strategy metadata/telemetry")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat(), description="Proposal generation UTC ISO timestamp")
