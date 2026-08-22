"""Unit tests for AI Agent Schemas and Specialized Swarm Agents."""

import pytest
from pydantic import ValidationError
from ai.agents.specialized_agents import (
    DevilsAdvocateAgent,
    FundamentalAgent,
    MacroAgent,
    SentimentAgent,
    SupervisorAgent,
    TechnicalAgent,
)
from ai.structured_output.schemas import (
    AgentAnalysis,
    AgentCritique,
    AgentDirection,
    AgentRole,
    SupervisorSynthesis,
)


@pytest.fixture
def sample_market_data():
    return {
        "price": 150.0,
        "macro": {"cpi_yoy": 2.5, "fed_funds_rate": 5.0, "net_liquidity_trend": "EXPANDING"},
        "indicators": {"rsi_14": 58.0, "supertrend_direction": "BULLISH", "ema_20": 145.0},
        "fundamentals": {"revenue_growth_yoy": 22.0, "operating_margin": 35.0, "pe_ratio": 26.0},
        "sentiment": {"news_sentiment_score": 0.70, "put_call_ratio": 0.68},
    }


def test_agent_analysis_schema_validation():
    """Verify AgentAnalysis strict Pydantic validation."""
    valid_analysis = AgentAnalysis(
        agent_id="macro-01",
        role=AgentRole.MACRO,
        asset="AAPL",
        direction=AgentDirection.BULLISH,
        score=85.0,
        confidence=0.90,
        thesis="Macro liquidity conditions support continued multiple expansion.",
        evidence=["CPI down to 2.5%"],
        key_risks=["Unexpected rate hike"],
    )
    assert valid_analysis.score == 85.0
    assert valid_analysis.direction == AgentDirection.BULLISH

    # Score out of bounds (> 100) must raise ValidationError
    with pytest.raises(ValidationError):
        AgentAnalysis(
            agent_id="macro-01",
            role=AgentRole.MACRO,
            asset="AAPL",
            direction=AgentDirection.BULLISH,
            score=150.0,
            confidence=0.90,
            thesis="Invalid score",
        )


def test_specialized_swarm_agents_execution(sample_market_data):
    """Verify all domain-specialized agents execute and return structured output."""
    macro = MacroAgent().analyze("AAPL", sample_market_data, "BULL_TRENDING")
    tech = TechnicalAgent().analyze("AAPL", sample_market_data, "BULL_TRENDING")
    fund = FundamentalAgent().analyze("AAPL", sample_market_data, "BULL_TRENDING")
    sent = SentimentAgent().analyze("AAPL", sample_market_data, "BULL_TRENDING")

    for analysis in [macro, tech, fund, sent]:
        assert isinstance(analysis, AgentAnalysis)
        assert analysis.asset == "AAPL"
        assert 0.0 <= analysis.score <= 100.0
        assert 0.0 <= analysis.confidence <= 1.0
        assert len(analysis.evidence) > 0
        assert len(analysis.key_risks) > 0


def test_devils_advocate_critique_generation(sample_market_data):
    """Verify Devil's Advocate generates adversarial critique."""
    tech = TechnicalAgent().analyze("NVDA", sample_market_data)
    critic = DevilsAdvocateAgent()
    critique = critic.critique(tech)

    assert isinstance(critique, AgentCritique)
    assert critique.critic_role == AgentRole.DEVILS_ADVOCATE
    assert critique.target_agent_id == tech.agent_id
    assert len(critique.identified_blindspots) > 0
    assert critique.severity_score > 5.0
