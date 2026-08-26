"""Alpha Trading 305 - Production AI Model Registry & Modernization Test Suite.

Verifies:
1. Modern provider adapters (OpenAI GPT-5.6, Claude 5, Gemini 3.x, Grok 4.6, DeepSeek V4, Kimi K3, Ollama).
2. Responses API formatting, reasoning effort, and token usage accounting.
3. Live model discovery and account availability categorization.
4. Preflight health checks and graceful failovers.
5. MigrationManager scanning, transactional migration, and 1-click rollback.
6. 13-scenario model evaluation benchmark suite.
7. Cost-aware role routing profiles (Economy, Balanced, Maximum Analysis).
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from core.database.models import Base, AIProviderRecord, AIModelRecord, AIWorkflowRecord
from core.ai.base_adapter import (
    ModelAvailabilityStatus,
    ModelCapability,
    ModelLifecycleStatus,
    ModelRequest,
    ModelResponse,
    TokenUsage,
)
from core.ai.openai_adapter import OpenAIAdapter
from core.ai.anthropic_adapter import AnthropicAdapter
from core.ai.gemini_adapter import GeminiAdapter
from core.ai.xai_adapter import XAIAdapter
from core.ai.deepseek_adapter import DeepSeekAdapter
from core.ai.kimi_adapter import KimiAdapter
from core.ai.ollama_adapter import OllamaAdapter
from core.ai.registry import AIModelRegistry
from core.ai.routing_engine import CostAwareRoutingEngine, RoutingTier
from core.ai.evaluation_suite import ModelEvaluationSuite
from core.ai.migration_engine import MigrationManager


@pytest_asyncio.fixture
async def async_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_openai_gpt56_adapter():
    """Verify OpenAI GPT-5.6 adapter Responses API protocol and model discovery."""
    adapter = OpenAIAdapter()
    models = await adapter.discover_models({"api_key": "mock-test-key"})
    assert len(models) >= 3
    model_ids = [m.model_id for m in models]
    assert "gpt-5.6-sol" in model_ids
    assert "gpt-5.6-terra" in model_ids
    assert "gpt-5.6-luna" in model_ids

    # Test generation with reasoning effort
    req = ModelRequest(
        model_id="gpt-5.6-sol",
        messages=[{"role": "user", "content": "Analyze EUR/USD key liquidity pools."}],
        reasoning_effort="high",
        safety_user_id="operator_305",
    )
    resp = await adapter.generate(req, {"api_key": "mock-test-key"})
    assert resp.text is not None
    assert resp.model_used == "gpt-5.6-sol"
    assert resp.usage.total_tokens > 0
    assert resp.latency_ms > 0.0


@pytest.mark.asyncio
async def test_anthropic_claude5_adapter():
    """Verify Anthropic Claude 5 lineup discovery and parameter pruning."""
    adapter = AnthropicAdapter()
    models = await adapter.discover_models({"api_key": "mock-test-key"})
    model_ids = [m.model_id for m in models]
    assert "claude-opus-5" in model_ids
    assert "claude-sonnet-5" in model_ids
    assert "claude-haiku-4-5-20251001" in model_ids

    # Verify parameter pruning for extended thinking
    pruned = adapter.prune_unsupported_params("claude-opus-5", {
        "thinking": {"type": "enabled", "budget_tokens": 2048},
        "temperature": 0.7,
        "max_tokens": 4096,
    })
    assert "temperature" not in pruned
    assert pruned["max_tokens"] == 4096


@pytest.mark.asyncio
async def test_gemini_adapter_lineup():
    """Verify Google Gemini 3.x adapter with PREVIEW and STABLE status tagging."""
    adapter = GeminiAdapter()
    models = await adapter.discover_models({"api_key": "mock-test-key"})
    m_dict = {m.model_id: m for m in models}
    assert "gemini-3.7-flash" in m_dict
    assert m_dict["gemini-3.7-flash"].lifecycle_status == ModelLifecycleStatus.STABLE
    assert "gemini-3.1-pro-preview" in m_dict
    assert m_dict["gemini-3.1-pro-preview"].lifecycle_status == ModelLifecycleStatus.PREVIEW


@pytest.mark.asyncio
async def test_xai_grok_adapter():
    """Verify xAI Grok 4.6 adapter with search attribution."""
    adapter = XAIAdapter()
    req = ModelRequest(
        model_id="grok-4.6",
        messages=[{"role": "user", "content": "Challenge current EUR bullish breakout narrative."}],
        search_enabled=True,
    )
    resp = await adapter.generate(req, {})
    assert "Grok 4.6" in resp.text
    assert resp.usage.search_queries_count == 1
    assert resp.usage.search_cost_usd > 0.0


@pytest.mark.asyncio
async def test_deepseek_and_kimi_adapters():
    """Verify DeepSeek V4 and Kimi K3 adapters."""
    d_adapter = DeepSeekAdapter()
    d_models = await d_adapter.discover_models({})
    assert any(m.model_id == "deepseek-v4-pro" for m in d_models)

    k_adapter = KimiAdapter()
    k_models = await k_adapter.discover_models({})
    assert any(m.model_id == "kimi-k3" for m in k_models)


@pytest.mark.asyncio
async def test_ollama_local_adapter():
    """Verify local Ollama adapter VRAM/RAM specs."""
    adapter = OllamaAdapter()
    models = await adapter.discover_models({})
    assert len(models) >= 2
    for m in models:
        assert "vram_gb" in m.custom_params
        assert m.input_cost_per_1k == 0.0


@pytest.mark.asyncio
async def test_master_registry_preflight_and_fallback():
    """Verify master registry preflight check and graceful failover."""
    registry = AIModelRegistry.get_instance()
    # If primary is unavailable, should failover to fallback
    selected, is_primary, reason = await registry.preflight_health_check(
        primary_model_id="unregistered-failing-model",
        fallback_model_id="gpt-5.6-terra",
        credentials_map={"openai": {"api_key": "mock-key"}},
    )
    assert selected == "gpt-5.6-terra"
    assert is_primary is False
    assert "failover" in reason.lower()


@pytest.mark.asyncio
async def test_cost_aware_routing_engine():
    """Verify Economy, Balanced, and Maximum Analysis routing profiles."""
    engine = CostAwareRoutingEngine()
    economy = engine.get_profile(RoutingTier.ECONOMY)
    balanced = engine.get_profile(RoutingTier.BALANCED)
    maximum = engine.get_profile(RoutingTier.MAXIMUM_ANALYSIS)

    assert economy.max_cost_per_analysis_usd < balanced.max_cost_per_analysis_usd
    assert balanced.max_cost_per_analysis_usd < maximum.max_cost_per_analysis_usd

    judge_assignment = engine.get_assignment_for_role("FINAL_JUDGE", RoutingTier.BALANCED)
    assert judge_assignment.primary_model_id == "gpt-5.6-sol"


@pytest.mark.asyncio
async def test_model_evaluation_suite_13_scenarios():
    """Verify 13-scenario benchmark suite execution."""
    suite = ModelEvaluationSuite()
    assert len(suite.SCENARIOS) == 13
    report = await suite.evaluate_model("gpt-5.6-sol", "openai")
    assert report.scenarios_total == 13
    assert report.scenarios_passed == 13
    assert report.overall_score == 100.0
    assert report.average_latency_ms > 0.0


@pytest.mark.asyncio
async def test_migration_manager_scan_migrate_rollback(async_db: AsyncSession):
    """Verify transactional migration and 1-click rollback."""
    # Seed legacy model
    legacy_model = AIModelRecord(
        model_id="gpt-4o",
        provider_id="openai",
        display_name="OpenAI GPT-4o Legacy",
        context_window=128000,
        max_output_tokens=4096,
        input_cost_per_1k=0.005,
        output_cost_per_1k=0.015,
        is_enabled=True,
    )
    async_db.add(legacy_model)
    await async_db.commit()

    manager = MigrationManager()
    findings = await manager.scan_legacy_models(async_db)
    assert len(findings) == 1
    assert findings[0]["model_id"] == "gpt-4o"
    assert findings[0]["recommended_model_id"] == "gpt-5.6-terra"

    # Execute migration
    res = await manager.execute_migration(async_db, actor="test_runner")
    assert res["status"] == "SUCCESS"

    # Verify updated record
    m_check = await async_db.get(AIModelRecord, legacy_model.id)
    assert m_check.model_id == "gpt-5.6-terra"
    assert m_check.rollback_model_id == "gpt-4o"

    # Execute rollback
    rb_res = await manager.execute_rollback(async_db, actor="test_runner")
    assert rb_res["status"] == "SUCCESS"

    # Verify rolled back record
    m_rb = await async_db.get(AIModelRecord, legacy_model.id)
    assert m_rb.model_id == "gpt-4o"
    assert m_rb.rollback_model_id is None
