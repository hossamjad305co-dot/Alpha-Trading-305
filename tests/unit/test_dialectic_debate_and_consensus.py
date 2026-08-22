"""Unit tests for Dialectic Debate Engine and Multi-Model Consensus Engine."""

import pytest
from ai.consensus.multi_model_consensus import (
    ModelPrediction,
    ModelVote,
    MultiModelConsensusEngine,
)
from ai.debate.dialect_debate import DialecticDebateEngine


@pytest.fixture
def sample_market_data():
    return {
        "price": 200.0,
        "macro": {"cpi_yoy": 2.2, "fed_funds_rate": 4.75, "net_liquidity_trend": "EXPANDING"},
        "indicators": {"rsi_14": 62.0, "supertrend_direction": "BULLISH", "ema_20": 192.0},
        "fundamentals": {"revenue_growth_yoy": 28.0, "operating_margin": 38.0, "pe_ratio": 30.0},
        "sentiment": {"news_sentiment_score": 0.80, "put_call_ratio": 0.60},
    }


def test_dialectic_debate_two_round_execution(sample_market_data):
    """Verify DialecticDebateEngine runs Round 1, Round 2, and Supervisor Synthesis."""
    debate_engine = DialecticDebateEngine()
    result = debate_engine.run_debate("AAPL", sample_market_data, regime="BULL_TRENDING")

    assert result["asset"] == "AAPL"
    assert len(result["round_1_theses"]) == 4
    assert len(result["round_2_critiques"]) == 1
    assert result["synthesis"] is not None
    assert result["synthesis"]["final_direction"] in ["BULLISH", "BEARISH", "NEUTRAL"]
    assert result["synthesis"]["disagreement_index"] >= 0.0
    assert result["synthesis"]["uncertainty_entropy"] >= 0.0
    assert result["trade_proposal"] is not None


def test_multi_model_consensus_unanimous_bullish():
    """Verify consensus calculation when models are in strong agreement."""
    engine = MultiModelConsensusEngine(consensus_threshold=65.0)
    preds = [
        ModelPrediction(model_name="gpt-4o", provider="OpenAI", vote=ModelVote.BULLISH, confidence=0.90, rationale="Breakout"),
        ModelPrediction(model_name="claude-3-5-sonnet", provider="Anthropic", vote=ModelVote.BULLISH, confidence=0.88, rationale="Momentum"),
        ModelPrediction(model_name="gemini-1-5-pro", provider="Google", vote=ModelVote.BULLISH, confidence=0.85, rationale="Fundamental growth"),
    ]

    res = engine.compute_consensus("NVDA", preds)
    assert res.is_consensus_achieved is True
    assert res.final_vote == ModelVote.BULLISH
    assert res.consensus_score >= 80.0
    assert res.uncertainty_entropy < 0.20  # Very low entropy (high certainty)
    assert res.disagreement_index < 0.10


def test_multi_model_consensus_high_disagreement_blocks_proposal():
    """Verify high disagreement / entropy rejects consensus gate."""
    engine = MultiModelConsensusEngine(consensus_threshold=65.0, max_entropy_allowed=1.20)
    preds = [
        ModelPrediction(model_name="gpt-4o", provider="OpenAI", vote=ModelVote.BULLISH, confidence=0.85, rationale="Bullish"),
        ModelPrediction(model_name="claude-3-5-sonnet", provider="Anthropic", vote=ModelVote.BEARISH, confidence=0.85, rationale="Bearish"),
        ModelPrediction(model_name="gemini-1-5-pro", provider="Google", vote=ModelVote.NEUTRAL, confidence=0.60, rationale="Uncertain"),
    ]

    res = engine.compute_consensus("TSLA", preds)
    assert res.is_consensus_achieved is False
    assert res.final_vote == ModelVote.NEUTRAL
    assert res.uncertainty_entropy > 1.20  # High entropy indicates high disagreement
