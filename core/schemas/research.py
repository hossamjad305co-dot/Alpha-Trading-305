"""Alpha Trading 305 - Market & Research Schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from core.domain.entities import StructuredAgentOutput, ConsensusResult, MarketRegime


class OHLCVBar(BaseModel):
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    vwap: Optional[float] = None


class MarketPriceResponse(BaseModel):
    symbol: str
    price: float
    change_24h_pct: float
    high_24h: float
    low_24h: float
    volume_24h: float
    asset_class: str
    last_updated: str


class OrderBookLevel(BaseModel):
    price: float
    size: float


class OrderBookResponse(BaseModel):
    symbol: str
    bids: List[OrderBookLevel]
    asks: List[OrderBookLevel]
    timestamp: str


class NewsArticleResponse(BaseModel):
    id: str
    title: str
    source: str
    url: Optional[str]
    published_at: str
    summary: Optional[str]
    sentiment_score: float
    entities: List[str]
    reliability_score: float


class MacroIndicatorResponse(BaseModel):
    name: str
    value: float
    unit: str
    change: float
    period: str
    impact: str  # HIGH, MEDIUM, LOW


class ResearchAnalysisRequest(BaseModel):
    symbol: str = Field(..., description="Ticker / pair e.g. AAPL, NVDA, BTC/USDT")
    asset_class: str = Field(default="EQUITY")
    timeframe: str = Field(default="1d")
    include_agents: Optional[List[str]] = None
    force_refresh: bool = False


class DebateDebriefResponse(BaseModel):
    asset: str
    timestamp: str
    consensus: ConsensusResult
    agents: List[StructuredAgentOutput]
    regime: MarketRegime
    invalidation_summary: List[str]
