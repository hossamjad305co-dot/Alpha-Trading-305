"""Unit tests for Consensus Engine."""

import pytest
from consensus.engine import ConsensusEngine
from core.domain.entities import MarketRegime, StructuredAgentOutput


def test_consensus_calculation():
    engine = ConsensusEngine()
    outputs = [
        StructuredAgentOutput(
            agent="Technical Analyst", asset="AAPL", thesis="Bullish structure",
            bull_case="Breakout", bear_case="Pullback", evidence=["SMA20 > SMA50"],
            score=80.0, confidence=0.85,
        ),
        StructuredAgentOutput(
            agent="Fundamental Analyst", asset="AAPL", thesis="Strong margins",
            bull_case="FCF expansion", bear_case="High PE", evidence=["Margin 32%"],
            score=75.0, confidence=0.80,
        ),
        StructuredAgentOutput(
            agent="Quant Analyst", asset="AAPL", thesis="Positive factor z-score",
            bull_case="Top decile momentum", bear_case="Short term drift", evidence=["z-score 1.2"],
            score=85.0, confidence=0.90,
        ),
    ]

    consensus = engine.compute_consensus(
        asset="AAPL",
        agent_outputs=outputs,
        market_regime=MarketRegime.BULL_TRENDING,
    )

    assert consensus.consensus_score >= 75.0
    assert consensus.recommendation == "BUY"
    assert consensus.target_allocation_pct > 0.0
    assert "Technical Analyst" in consensus.agent_weights
