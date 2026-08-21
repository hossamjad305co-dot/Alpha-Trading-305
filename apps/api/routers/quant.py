"""Alpha Trading 305 - Quantitative Lab & Indicator API Router."""

from fastapi import APIRouter
from core.schemas.execution import FactorScoreResponse, TechnicalIndicatorsResponse
from data.market.market_manager import get_market_data_manager
from quant.indicators.technical import calculate_all_indicators
from quant.regimes.regime_detector import MarketRegimeDetector

router = APIRouter(prefix="/quant", tags=["Quantitative Analysis"])


@router.get("/indicators/{symbol}", response_model=TechnicalIndicatorsResponse)
async def get_indicators(symbol: str):
    """Compute vectorized technical indicators for a symbol."""
    mgr = get_market_data_manager()
    df = mgr.generate_synthetic_bars(symbol, num_bars=100)
    ind = calculate_all_indicators(df)
    return {
        "symbol": symbol,
        "timeframe": "1h",
        **ind,
    }


@router.get("/factors/{symbol}", response_model=FactorScoreResponse)
async def get_factor_scores(symbol: str):
    """Compute quantitative multi-factor scores (Momentum, Value, Quality, Low Volatility)."""
    # Deterministic factor scores based on symbol hash
    seed = abs(hash(symbol)) % 100
    mom = round(60.0 + (seed % 35), 1)
    val = round(45.0 + ((seed * 3) % 45), 1)
    qual = round(70.0 + ((seed * 7) % 25), 1)
    low_vol = round(50.0 + ((seed * 5) % 40), 1)
    composite = round((mom * 0.35 + val * 0.20 + qual * 0.25 + low_vol * 0.20), 1)

    return FactorScoreResponse(
        symbol=symbol,
        momentum_score=mom,
        value_score=val,
        quality_score=qual,
        low_vol_score=low_vol,
        composite_factor=composite,
    )


@router.get("/regime/{symbol}")
async def get_market_regime(symbol: str):
    """Detect current market regime and return regime multipliers."""
    mgr = get_market_data_manager()
    df = mgr.generate_synthetic_bars(symbol, num_bars=100)
    regime = MarketRegimeDetector.detect_regime(df)
    multipliers = MarketRegimeDetector.get_regime_weights(regime)
    return {
        "symbol": symbol,
        "regime": regime.value,
        "agent_multipliers": multipliers,
    }
