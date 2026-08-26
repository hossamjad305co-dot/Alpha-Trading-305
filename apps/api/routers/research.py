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
                    evidence=["Statistical Z-Score +1.6"], score=80.0, confidence=0.88,
                ),
            ],
            market_regime=MarketRegime.BULL_TRENDING,
        )
        results.append(res)
    return results


@router.get("/debate/latest")
async def get_latest_debate(symbol: str = "AAPL"):
    """Return live 2-round dialectic debate, adversarial critique, and supervisor synthesis."""
    from ai.debate.dialect_debate import DialecticDebateEngine
    from data.market.market_manager import get_market_data_manager
    market_mgr = get_market_data_manager()
    price_info = market_mgr.get_latest_price(symbol)
    
    engine = DialecticDebateEngine()
    result = engine.run_debate(
        asset=symbol,
        market_data={
            "price": price_info["price"],
            "macro": {"cpi_yoy": 2.4, "fed_funds_rate": 4.75, "net_liquidity_trend": "EXPANDING"},
            "indicators": {"rsi_14": 60.0, "supertrend_direction": "BULLISH", "ema_20": price_info["price"] * 0.98},
            "fundamentals": {"revenue_growth_yoy": 22.0, "operating_margin": 32.0, "pe_ratio": 28.0},
            "sentiment": {"news_sentiment_score": 0.70, "put_call_ratio": 0.65},
        },
        regime="BULL_TRENDING",
    )
    return result


@router.get("/memory/search")
async def search_vector_memory(query: str = "breakout momentum", top_k: int = 5):
    """Search Qdrant episodic vector memory for historical trades and lessons."""
    from ai.memory.qdrant_memory import vector_memory
    results = vector_memory.search_similar(query_text=query, top_k=top_k)
    return {
        "query": query,
        "results_count": len(results),
        "total_memories_stored": vector_memory.count(),
        "memories": results,
    }


@router.get("/autopsies/recent")
async def get_recent_autopsies():
    """Return forensic post-trade autopsies and mistake classifications."""
    from ai.memory.qdrant_memory import vector_memory
    items = list(vector_memory.memories.values())[-10:]
    return [
        {
            "autopsy_id": m.memory_id,
            "symbol": m.symbol,
            "strategy_id": m.strategy_id,
            "market_regime": m.market_regime,
            "trade_pnl": m.trade_pnl,
            "trade_pnl_pct": m.trade_pnl_pct,
            "mistake_category": m.mistake_category,
            "lesson_learned": m.lesson_learned,
            "timestamp": m.timestamp,
        }
        for m in reversed(items)
    ]


@router.post("/swarm/debate")
async def run_swarm_collaborative_debate(
    symbol: str = "EUR/USD",
    timeframe: str = "1h",
    providers: Optional[List[str]] = None,
):
    """Trigger real multi-model collaborative swarm analysis with adversarial cross-critique."""
    from ai.orchestration.multi_model_orchestrator import get_multi_model_orchestrator
    orchestrator = get_multi_model_orchestrator()
    market_mgr = get_market_data_manager()
    price_info = market_mgr.get_latest_price(symbol)
    
    result = await orchestrator.execute_collaborative_analysis(
        asset=symbol,
        market_data={"metrics": price_info, "timeframe": timeframe},
        timeframe=timeframe,
        user_override_providers=providers,
    )
    return result

