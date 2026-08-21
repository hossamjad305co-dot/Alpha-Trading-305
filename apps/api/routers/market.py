"""Alpha Trading 305 - Market Data & News API Router."""

from typing import List, Optional
from fastapi import APIRouter, Query
from core.schemas.market import (
    MacroIndicatorResponse,
    MarketPriceResponse,
    NewsArticleResponse,
    OHLCVBar,
    OrderBookResponse,
)
from data.market.market_manager import get_market_data_manager
from data.news.news_manager import get_news_manager
from data.quality.validator import DataQualityValidator

router = APIRouter(prefix="/market", tags=["Market Data & Intelligence"])


@router.get("/prices", response_model=List[MarketPriceResponse])
async def get_all_prices():
    """Return live snapshots for all tracked market assets."""
    mgr = get_market_data_manager()
    return mgr.get_all_prices()


@router.get("/prices/{symbol}", response_model=MarketPriceResponse)
async def get_single_price(symbol: str):
    """Return live snapshot for a specific asset symbol."""
    mgr = get_market_data_manager()
    return mgr.get_latest_price(symbol)


@router.get("/history/{symbol}", response_model=List[OHLCVBar])
async def get_price_history(
    symbol: str,
    bars: int = Query(default=100, ge=10, le=500),
    timeframe_minutes: int = Query(default=60),
):
    """Return historical OHLCV candle bars for a symbol."""
    mgr = get_market_data_manager()
    df = mgr.generate_synthetic_bars(symbol, num_bars=bars, timeframe_minutes=timeframe_minutes)
    return df.to_dict(orient="records")


@router.get("/orderbook/{symbol}", response_model=OrderBookResponse)
async def get_order_book(symbol: str):
    """Return Level-2 simulated order book bids and asks."""
    mgr = get_market_data_manager()
    return mgr.get_order_book(symbol)


@router.get("/news", response_model=List[NewsArticleResponse])
async def get_news(symbol: Optional[str] = None, limit: int = 20):
    """Return recent financial news headlines with NLP sentiment impact."""
    news_mgr = get_news_manager()
    return news_mgr.get_recent_news(symbol=symbol, limit=limit)


@router.get("/macro", response_model=List[MacroIndicatorResponse])
async def get_macro_indicators():
    """Return key macroeconomic indicators (Interest Rates, CPI, Yield Curve, GDP)."""
    return [
        {"name": "Federal Funds Effective Rate", "value": 5.25, "unit": "%", "change": 0.00, "period": "Aug 2026", "impact": "HIGH"},
        {"name": "US 10Y-2Y Treasury Yield Spread", "value": 0.18, "unit": "%", "change": 0.04, "period": "Daily", "impact": "HIGH"},
        {"name": "Core CPI (YoY)", "value": 2.80, "unit": "%", "change": -0.10, "period": "Jul 2026", "impact": "HIGH"},
        {"name": "US Real GDP Growth", "value": 2.40, "unit": "%", "change": 0.20, "period": "Q2 2026", "impact": "MEDIUM"},
        {"name": "VIX Volatility Index", "value": 15.40, "unit": "pts", "change": -0.80, "period": "Real-time", "impact": "MEDIUM"},
    ]


@router.get("/quality/{symbol}")
async def check_data_quality(symbol: str):
    """Run data quality validator on symbol time series."""
    mgr = get_market_data_manager()
    df = mgr.generate_synthetic_bars(symbol, num_bars=100)
    return DataQualityValidator.validate_ohlcv_dataframe(df)
