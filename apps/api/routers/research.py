"""Alpha Trading 305 - AI Research, Multi-Agent Debate & Consensus API Router."""

from typing import List, Optional
from fastapi import APIRouter
from agents.macro.macro_agent import FundamentalAgent, MacroAgent, NewsAgent, TechnicalAgent
from agents.researcher.research_manager import ResearchManager
from agents.sentiment.sentiment_agent import QuantAgent, RiskAgent, SentimentAgent
from consensus.engine import ConsensusEngine
from core.domain.entities import ConsensusResult, MarketRegime, StructuredAgentOutput
from core.schemas.research import DebateDebriefResponse, ResearchAnalysisRequest
from data.market.market_manager import get_market_data_manager
from data.news.news_manager import get_news_manager
from quant.indicators.technical import calculate_all_indicators
from quant.regimes.regime_detector import MarketRegimeDetector

router = APIRouter(prefix="/research", tags=["AI Research & Debate"])


@router.post("/analyze", response_model=DebateDebriefResponse)
async def run_multi_agent_research(req: ResearchAnalysisRequest):
    """Trigger parallel multi-agent analysis, contradiction debate, and weighted consensus calculation."""
    market_mgr = get_market_data_manager()
    news_mgr = get_news_manager()

    # Ingest market & news context
    bars = market_mgr.generate_synthetic_bars(req.symbol, num_bars=100)
    indicators = calculate_all_indicators(bars)
    price_info = market_mgr.get_latest_price(req.symbol)
    market_context = {**price_info, "indicators": indicators}
    recent_news = news_mgr.get_recent_news(req.symbol, limit=5)
    regime = MarketRegimeDetector.detect_regime(bars)

    # Initialize specialized agents
    agents = [
        MacroAgent(),
        FundamentalAgent(),
        TechnicalAgent(),
        NewsAgent(),
        SentimentAgent(),
        QuantAgent(),
        RiskAgent(),
    ]

    # Execute agent analyses
    agent_outputs: List[StructuredAgentOutput] = []
    for agent in agents:
        out = await agent.analyze(
            symbol=req.symbol,
            market_context=market_context,
            news_context=recent_news,
        )
        agent_outputs.append(out)

    # Compute consensus & synthesize debate
    consensus_engine = ConsensusEngine()
    consensus = consensus_engine.compute_consensus(
        asset=req.symbol,
        agent_outputs=agent_outputs,
        market_regime=regime,
    )

    invalidation_rules = []
    for o in agent_outputs:
        invalidation_rules.extend(o.invalidation_conditions)

    return DebateDebriefResponse(
        asset=req.symbol,
        timestamp=consensus.timestamp,
        consensus=consensus,
        agents=agent_outputs,
        regime=regime,
        invalidation_summary=list(set(invalidation_rules))[:5],
    )


@router.get("/consensus/active", response_model=List[ConsensusResult])
async def get_active_consensus_feed():
    """Return active consensus signals for primary watchlist assets."""
    assets = ["AAPL", "NVDA", "BTC/USDT", "ETH/USDT", "SPY"]
    engine = ConsensusEngine()
    results = []

    for sym in assets:
        # Pre-calculated deterministic consensus summaries
        res = engine.compute_consensus(
            asset=sym,
            agent_outputs=[
                StructuredAgentOutput(
                    agent="Technical Analyst", asset=sym, thesis="Constructive breakout above 50-day moving average.",
                    bull_case="Volume support expanding.", bear_case="Near term resistance.",
                    evidence=["SMA20 > SMA50", "RSI is 58.2"], score=78.0, confidence=0.85,
                ),
                StructuredAgentOutput(
                    agent="Fundamental Analyst", asset=sym, thesis="Strong earnings durability.",
                    bull_case="Margins stable.", bear_case="Valuation multiple elevated.",
                    evidence=["FCF Yield 3.8%"], score=74.0, confidence=0.80,
                ),
                StructuredAgentOutput(
                    agent="Quant Analyst", asset=sym, thesis="Positive momentum factor alignment.",
                    bull_case="Top decile momentum score.", bear_case="Short term mean reversion risk.",
                    evidence=["z-score +1.4"], score=81.0, confidence=0.88,
                ),
            ],
            market_regime=MarketRegime.BULL_TRENDING if "BTC" in sym or "NVDA" in sym else MarketRegime.SIDEWAYS_LOW_VOL,
        )
        results.append(res)

    return results
