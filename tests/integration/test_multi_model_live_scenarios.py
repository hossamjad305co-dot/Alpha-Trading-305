"""Alpha Trading 305 - Real Multi-Model Collaboration & Fallback Verification.

Executes the 3 required dialectic scenarios:
Scenario 1: Normal Institutional Market Analysis (Consensus buy/sell evaluation)
Scenario 2: Contradictory Market Evidence (Macro vs Technical conflict handled by Devil's Advocate)
Scenario 3: AI Provider Outage / Failure (Automatic fallback to secondary model & deterministic quant filter)
"""

import asyncio
import pytest
from ai.orchestration.multi_model_orchestrator import (
    MultiModelOrchestrationEngine,
    SwarmRole,
    get_multi_model_orchestrator,
)
from ai.providers.manager import AIProviderManager
from ai.providers.mock_provider import MockAIProvider
from core.database.session import init_db


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    asyncio.run(init_db())


@pytest.mark.asyncio
async def test_scenario_1_normal_market_analysis():
    """Scenario 1: Normal market analysis with multi-model collaboration."""
    orchestrator = get_multi_model_orchestrator()
    market_data = {
        "metrics": {
            "symbol": "EUR/USD",
            "price": 1.0850,
            "rsi_14": 56.4,
            "trend_50_200": "GOLDEN_CROSS",
            "volume_24h": 4200000,
            "macro_regime": "NEUTRAL_GROWTH",
        }
    }

    result = await orchestrator.execute_collaborative_analysis(
        asset="EUR/USD",
        market_data=market_data,
        timeframe="1h",
        user_override_providers=["openai", "xai", "anthropic"],
    )

    assert result.session_id.startswith("deb-")
    assert result.asset == "EUR/USD"
    assert result.consensus_score >= 0.0
    assert result.confidence_score >= 0.0
    assert len(result.models_used) >= 2
    assert len(result.role_analyses) >= 3
    assert len(result.critiques) >= 1
    assert result.risk_decision in ["PASSED", "REJECTED"]
    assert result.total_cost_usd >= 0.0


@pytest.mark.asyncio
async def test_scenario_2_conflicting_market_evidence():
    """Scenario 2: Conflict between macro headwinds and technical breakout."""
    orchestrator = get_multi_model_orchestrator()
    contradictory_data = {
        "metrics": {
            "symbol": "GBP/USD",
            "price": 1.2940,
            "rsi_14": 78.5,  # Overbought technicals
            "trend_50_200": "BEARISH_DIVERGENCE",
            "macro": {
                "cpi_inflation": 3.8,  # Sticky inflation
                "central_bank_bias": "HAWKISH_HOLD",
            },
            "news_sentiment": "FEAR_OF_RECESSION",
        }
    }

    result = await orchestrator.execute_collaborative_analysis(
        asset="GBP/USD",
        market_data=contradictory_data,
        timeframe="4h",
        user_override_providers=["xai", "deepseek", "gemini"],
    )

    assert result.session_id.startswith("deb-")
    assert len(result.critiques) >= 1
    # Adversarial critic must record vulnerabilities / contradictions
    critic = result.critiques[0]
    assert "vulnerabilities" in critic or "contradictions" in critic


@pytest.mark.asyncio
async def test_scenario_3_provider_failure_and_fallback():
    """Scenario 3: Primary provider outage triggering graceful fallback."""
    # Build custom manager with mock and quant fallbacks
    custom_mgr = AIProviderManager()
    orchestrator = MultiModelOrchestrationEngine(provider_mgr=custom_mgr)

    # Force simulated error by requesting unconfigured provider
    result = await orchestrator.execute_collaborative_analysis(
        asset="BTC/USDT",
        market_data={"metrics": {"price": 63500.0, "atr_14": 1250.0}},
        timeframe="1h",
        user_override_providers=["unknown_provider_1", "unknown_provider_2"],
    )

    assert result.session_id.startswith("deb-")
    assert result.risk_decision in ["PASSED", "REJECTED"]
    assert len(result.role_analyses) > 0
