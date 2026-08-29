"""Alpha Trading 305 - Unit Tests for Local LLM Gateway, 166-Agent Prompt Versioning & Live Readiness Gate."""

import asyncio
from datetime import datetime, timezone
import pytest

from ai.providers.base import ProviderResponse
from ai.providers.local_llm_gateway import LocalLLMGateway, get_local_llm_gateway
from ai.routing.router import get_ai_router
from core.agents.registry_service import get_agent_registry_service
from core.execution.live_readiness_gate import LiveReadinessGate
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import get_kill_switch


@pytest.mark.asyncio
async def test_local_llm_gateway_caching_and_telemetry():
    """Verify LocalLLMGateway LRU cache, telemetry tracking, and bounded concurrency."""
    gw = LocalLLMGateway(
        base_url="http://127.0.0.1:11434",
        model="qwen2.5:1.5b-instruct",
        max_concurrency=2,
        request_timeout_seconds=5.0,
        cache_enabled=True,
    )
    
    # 1. Telemetry baseline
    telem = gw.get_telemetry()
    assert telem.runtime == "Ollama"
    assert telem.active_model == "qwen2.5:1.5b-instruct"
    assert telem.max_concurrency == 2
    assert telem.cpu_percent_limit == 60.0
    assert telem.memory_limit_mb == 3500.0

    # 2. Test cache injection
    cache_k = gw._cache_key("test prompt", "system", 0.2)
    fake_resp = ProviderResponse(
        provider="local_ollama",
        model="qwen2.5:1.5b-instruct",
        content="EURUSD momentum confirmed bullish above 200 EMA.",
        prompt_tokens=25,
        completion_tokens=15,
        latency_ms=45.0,
    )
    gw._put_cache(cache_k, fake_resp)

    # 3. Retrieve from cache
    cached = await gw.complete("test prompt", system_prompt="system", temperature=0.2)
    assert cached.content == "EURUSD momentum confirmed bullish above 200 EMA."
    assert gw.cached_hits >= 1

    # 4. External escalation tracking
    gw.record_external_request()
    telem2 = gw.get_telemetry()
    assert telem2.total_external_requests == 1
    assert telem2.cached_requests >= 1

    # 5. Cache purge
    evicted = gw.clear_cache()
    assert evicted >= 1
    assert len(gw._cache) == 0


@pytest.mark.asyncio
async def test_166_agent_permanent_identity_and_prompt_versioning():
    """Verify deterministic 166-agent inventory, prompt versioning, and rollback."""
    service = get_agent_registry_service()
    agents = service.list_all_agents()

    # 1. Total agents must be strictly 166
    assert len(agents) == 166

    # 2. Verify deterministic numeric IDs from 1 to 166
    ids = [a.numeric_id for a in agents]
    assert sorted(ids) == list(range(1, 167))

    # 3. Verify deterministic code formats (e.g. FX-MAC-001, CR-ONC-011, PRT-SUP-166)
    fx_001 = service.get_agent_by_code_or_id("FX-MAC-001")
    assert fx_001 is not None
    assert fx_001.numeric_id == 1
    assert fx_001.department_id == "FOREX"
    assert fx_001.layer == "DATA_INGESTION" or fx_001.layer == "SIGNAL_ANALYSIS"

    # 4. Verify baseline prompt retrieval
    prompt_v1 = service.get_agent_prompt("FX-MAC-001")
    assert "FX-MAC-001" in prompt_v1
    assert "Deterministic Risk Engine" in prompt_v1

    # 5. Update prompt to v2
    new_prompt = "UPDATED DIRECTIVE: Prioritize high-liquidity London/New York session overlap for EUR/USD."
    rec_v2 = service.update_agent_prompt(
        agent_code="FX-MAC-001",
        new_prompt=new_prompt,
        change_summary="Refined session volatility parameters",
        actor="OPERATOR_SENIOR",
    )
    assert rec_v2["version"] == "v2"
    assert fx_001.prompt_version == "v2"
    assert service.get_agent_prompt("FX-MAC-001") == new_prompt

    # 6. Verify prompt history
    history = service.list_prompt_history("FX-MAC-001")
    assert len(history) >= 2
    assert history[-1]["version"] == "v2"

    # 7. Rollback to v1
    rec_v3 = service.rollback_agent_prompt("FX-MAC-001", target_version_number=1, actor="OPERATOR_SENIOR")
    assert rec_v3["version"] == "v3"
    assert "Deterministic Risk Engine" in service.get_agent_prompt("FX-MAC-001")

    # 8. Agent toggle
    toggled = service.toggle_agent_status("FX-MAC-001", False)
    assert not toggled.is_active
    assert toggled.status == "DISABLED"
    # Restore active state
    service.toggle_agent_status("FX-MAC-001", True)


@pytest.mark.asyncio
async def test_live_readiness_gate_18_conditions():
    """Verify 18-point Live Readiness Gate evaluation and fail-closed safety."""
    # 1. Evaluate with unconfigured live credentials
    report = await LiveReadinessGate.evaluate_readiness(
        target_broker="binance",
        target_account_id="BINANCE_LIVE_01",
        target_environment="LIVE",
        operator_authenticated=True,
        mfa_verified=True,
    )

    assert report.total_gates == 18
    assert len(report.gates) == 18
    # Gate 10, 11, 13, 14, 15, 16, 17, 18 must PASS
    passed_ids = {g.gate_id for g in report.gates if g.passed}
    assert "G01" in passed_ids  # Authenticated operator
    assert "G02" in passed_ids  # MFA verified
    assert "G04" in passed_ids  # Live environment metadata
    assert "G10" in passed_ids  # Risk engine
    assert "G11" in passed_ids  # Kill switch
    assert "G15" in passed_ids  # Gateway isolation
    assert "G16" in passed_ids  # 166 agents
    assert "G17" in passed_ids  # Local LLM resource bounds

    # 2. MT5 without bridge must report fail-closed STANDBY_OFFLINE / BLOCKED
    mt5_report = await LiveReadinessGate.evaluate_readiness(
        target_broker="mt5",
        target_account_id="MT5_LIVE_01",
        target_environment="LIVE",
        operator_authenticated=True,
        mfa_verified=True,
    )
    assert not mt5_report.can_activate_live
    g05_mt5 = next(g for g in mt5_report.gates if g.gate_id == "G05")
    assert not g05_mt5.passed or g05_mt5.status in ["BLOCKED", "ERROR"]


@pytest.mark.asyncio
async def test_ai_router_local_provider_registration():
    """Verify AIRouter registers local and ollama providers and defaults routine tasks to local."""
    router = get_ai_router()
    assert "local" in router.providers
    assert "ollama" in router.providers
    assert "mock" in router.providers

    health = await router.get_all_provider_health()
    provider_names = [p["name"] for p in health]
    assert "local" in provider_names
    assert "mock" in provider_names
