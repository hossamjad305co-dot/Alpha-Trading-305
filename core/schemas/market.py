"""Alpha Trading 305 - Market Schemas."""

from typing import List, Optional
from pydantic import BaseModel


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
    url: Optional[str] = None
    published_at: str
    summary: Optional[str] = None
    sentiment_score: float
    entities: List[str]
    reliability_score: float


class MacroIndicatorResponse(BaseModel):
    name: str
    value: float
    unit: str
    change: float
    period: str
    impact: str
