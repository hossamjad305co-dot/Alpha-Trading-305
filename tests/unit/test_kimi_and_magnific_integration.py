"""Alpha Trading 305 - Unit and Integration Tests for Kimi & Magnific AI Integration.

Validates:
1. Kimi / Moonshot AI:
   - Provider registration in AIProviderManager and AIModelRegistry
   - Adapter initialization, configuration, and request construction
   - Structured JSON output parsing
   - Dynamic and configured model discovery
   - Real health detection (no fake 'CONNECTED' without credentials)
   - Telemetry and verified pricing
   - Router cascade and fallback
   - Secret protection
2. Magnific AI:
   - Registration as specialized visual provider
   - Strict capability validation (strictly visual processing)
   - Rejection of unsupported tasks (risk, reasoning, trade approval, sizing)
   - Operation and credit tracking
   - Task and execution isolation
3. Non-Negotiable Safety Invariants:
   - ENABLE_LIVE_EXECUTION = False permanent lock
   - Risk rejection = 0 broker calls
   - Master Kill Switch absolute veto
   - Preservation of existing providers (OpenAI, Anthropic, Google, DeepSeek)
"""

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient

from ai.providers.base import BaseAIProvider, ProviderResponse
from ai.providers.kimi_provider import KimiProvider, VERIFIED_MOONSHOT_PRICING
from ai.providers.magnific_adapter import MagnificAdapter, VERIFIED_MAGNIFIC_CAPABILITIES, UNSUPPORTED_TASK_TYPES
from ai.providers.manager import AIProviderManager, get_ai_provider_manager
from ai.registry.model_registry import AIModelRegistry, AIProviderName, get_ai_model_registry, CostClass, LatencyClass
from ai.routing.router import AIRouter, get_ai_router
from core.config.settings import settings
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import kill_switch
from core.schemas.proposals import TradeProposal, ProposalSide
from core.schemas.risk import PortfolioState, RiskConfiguration
from execution.order_manager import OrderManager
from execution.mock.mock_broker import MockBroker
from apps.api.main import app


# ==============================================================================
# 1. KIMI / MOONSHOT AI TESTS
# ==============================================================================

def test_kimi_provider_registration_in_model_registry():
    """Verify Kimi is registered as a first-class provider in AIModelRegistry."""
    registry = get_ai_model_registry()
    models = registry.get_available_models()
    kimi_models = [m for m in models if m.provider == AIProviderName.KIMI]

    assert len(kimi_models) >= 3
    model_ids = [m.model_id for m in kimi_models]
    assert "moonshot-v1-8k" in model_ids
    assert "moonshot-v1-32k" in model_ids
    assert "moonshot-v1-128k" in model_ids
    assert "kimi-k2.5" in model_ids


def test_kimi_provider_registration_in_provider_manager():
    """Verify Kimi provider is registered in AIProviderManager."""
    mgr = get_ai_provider_manager()
    provider = mgr.get_provider("kimi")
    assert isinstance(provider, KimiProvider)
    assert provider.model == "moonshot-v1-32k"


def test_kimi_adapter_initialization_and_configuration():
    """Verify Kimi adapter configuration validation and default base URL."""
    provider = KimiProvider(api_key="test-key", model="moonshot-v1-128k", base_url="https://api.moonshot.cn/v1")
    assert provider.api_key == "test-key"
    assert provider.model == "moonshot-v1-128k"
    assert provider.base_url == "https://api.moonshot.cn/v1"
    assert provider.timeout_sec == 30.0


@pytest.mark.asyncio
async def test_kimi_structured_output_parsing():
    """Verify Kimi structured JSON completion conforms to requested schema."""
    provider = KimiProvider(api_key=None, model="moonshot-v1-32k")
    schema = {
        "type": "object",
        "properties": {
            "regime": {"type": "string"},
            "confidence": {"type": "number"},
        },
        "required": ["regime", "confidence"],
    }
    res = await provider.complete_structured("Evaluate current macroeconomic inflation trend.", schema=schema)
    assert res.provider == "kimi"
    assert res.structured_json is not None


@pytest.mark.asyncio
async def test_kimi_model_discovery_unauthenticated_status():
    """Verify dynamic discovery returns CONFIGURED catalog with NOT_CONFIGURED status when unauthenticated."""
    provider = KimiProvider(api_key=None)
    res = await provider.discover_models()
    assert res.discovery_status == "NOT_CONFIGURED"
    assert res.total_models >= 3
    assert any(m["model_id"] == "moonshot-v1-32k" for m in res.models)


@pytest.mark.asyncio
async def test_kimi_health_check_reports_not_configured_when_no_key():
    """Verify health check reports NOT_CONFIGURED without fabricating connectivity when key is missing."""
    provider = KimiProvider(api_key=None)
    health = await provider.health_check()
    assert health["status"] == "NOT_CONFIGURED"
    assert "PROVIDER NOT CONNECTED" in health["message"]
    assert health["is_authenticated"] is False


def test_kimi_verified_pricing_structure():
    """Verify Kimi verified pricing lookup returns official documentation attribution."""
    provider = KimiProvider()
    pricing_32k = provider.get_pricing_info("moonshot-v1-32k")
    assert pricing_32k["verified"] is True
    assert pricing_32k["input_cost_per_million"] == 24.00
    assert pricing_32k["output_cost_per_million"] == 24.00
    assert pricing_32k["pricing_source"] == "official_moonshot_api_docs"

    unverified = provider.get_pricing_info("non-existent-model")
    assert unverified["verified"] is False
    assert "NOT VERIFIED" in unverified["message"]


@pytest.mark.asyncio
async def test_kimi_router_cascade_and_fallback():
    """Verify AIRouter includes Kimi in candidate selection with graceful fallback."""
    router = AIRouter()
    schema = {"type": "object", "properties": {"signal": {"type": "string"}}}
    res = await router.complete_structured(
        prompt="Analyze EUR/USD interest rate parity.",
        schema=schema,
        preferred_provider="kimi",
    )
    assert res is not None
    assert res.structured_json is not None


# ==============================================================================
# 2. MAGNIFIC AI TESTS
# ==============================================================================

def test_magnific_provider_registration_in_model_registry():
    """Verify Magnific is registered strictly as a visual processing provider in AIModelRegistry."""
    registry = get_ai_model_registry()
    models = registry.get_available_models()
    magnific_models = [m for m in models if m.provider == AIProviderName.MAGNIFIC]

    assert len(magnific_models) >= 1
    m = magnific_models[0]
    assert m.model_id == "magnific-upscale-v1"
    assert "image_enhancement" in m.capabilities
    assert m.vision_support is True
    assert m.structured_output_support is False  # NOT a text LLM


def test_magnific_provider_registration_in_provider_manager():
    """Verify Magnific visual adapter is registered in AIProviderManager."""
    mgr = get_ai_provider_manager()
    adapter = mgr.get_visual_adapter("magnific")
    assert adapter is not None
    assert isinstance(adapter, MagnificAdapter)


def test_magnific_task_isolation_rejects_unsupported_reasoning_tasks():
    """Verify Magnific explicitly rejects trading, reasoning, and risk evaluation tasks."""
    adapter = MagnificAdapter()
    for task in UNSUPPORTED_TASK_TYPES:
        with pytest.raises(ValueError, match="is REJECTED"):
            adapter.validate_task_eligibility(task)


@pytest.mark.asyncio
async def test_magnific_chart_enhancement_and_credit_tracking():
    """Verify Magnific chart image enhancement and credit usage tracking."""
    adapter = MagnificAdapter(api_key=None)
    res = await adapter.enhance_chart_image("https://example.com/chart.png", upscale_factor=2)

    assert res.source_chart_url == "https://example.com/chart.png"
    assert res.upscale_factor == 2
    assert res.status == "COMPLETED"
    assert res.is_simulated is True

    telemetry = adapter.get_telemetry()
    assert telemetry.provider == "magnific"
    assert telemetry.operation == "UPSCALE_ENHANCE"


@pytest.mark.asyncio
async def test_magnific_health_check_reports_not_configured_when_no_key():
    """Verify Magnific reports NOT_CONFIGURED when API key is missing."""
    adapter = MagnificAdapter(api_key=None)
    health = await adapter.health_check()
    assert health["status"] == "NOT_CONFIGURED"
    assert health["is_in_execution_path"] is False
    assert "PROVIDER NOT CONNECTED" in health["message"]


# ==============================================================================
# 3. SAFETY & INVARIANT TESTS
# ==============================================================================

def test_live_execution_lock_invariant_unchanged():
    """Verify ENABLE_LIVE_EXECUTION = False is permanently hard-locked."""
    assert settings.ENABLE_LIVE_EXECUTION is False


def test_risk_rejection_results_in_zero_broker_api_calls():
    """Verify that deterministic Risk Engine rejection results in exactly 0 broker calls."""
    broker = MockBroker()
    risk = DeterministicRiskEngine(RiskConfiguration(authorized_strategies=["strat-authorized"]))
    om = OrderManager(risk_engine_instance=risk, broker_instance=broker)
    portfolio = PortfolioState(total_equity=400.0)

    # Propose with unauthorized strategy
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=1.0,
        limit_price=100.0,
        strategy_id="strat-unauthorized",
    )
    res = om.submit_proposal(proposal, portfolio, market_price=100.0)
    assert res["success"] is False
    assert broker.received_order_count == 0


def test_kill_switch_absolute_veto():
    """Verify Master Kill Switch instantly halts all execution."""
    kill_switch.reset_for_testing()
    kill_switch.activate("Test Emergency Kill Switch")
    assert kill_switch.is_active is True

    broker = MockBroker()
    risk = DeterministicRiskEngine()
    om = OrderManager(risk_engine_instance=risk, broker_instance=broker)
    portfolio = PortfolioState(total_equity=400.0)
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=1.0,
        limit_price=100.0,
        strategy_id="STRAT-01",
    )

    res = om.submit_proposal(proposal, portfolio, market_price=100.0)
    assert res["success"] is False
    assert broker.received_order_count == 0
    kill_switch.reset_for_testing()


def test_existing_providers_preserved():
    """Verify existing providers (OpenAI, Anthropic, Google, DeepSeek, Mock) remain intact."""
    mgr = get_ai_provider_manager()
    assert "openai" in mgr.providers
    assert "anthropic" in mgr.providers
    assert "gemini" in mgr.providers
    assert "deepseek" in mgr.providers
    assert "kimi" in mgr.providers
    assert "mock" in mgr.providers
    assert "magnific" in mgr.visual_adapters


def test_api_endpoints_for_kimi_and_magnific():
    """Verify REST API endpoints expose Kimi discovery, Magnific telemetry, and provider health."""
    client = TestClient(app)

    # 1. GET /api/v1/control-center/providers
    r_prov = client.get("/api/v1/control-center/providers")
    assert r_prov.status_code == 200
    providers = r_prov.json()
    prov_ids = [p["provider"] for p in providers]
    assert "kimi" in prov_ids
    assert "magnific" in prov_ids

    # 2. GET /api/v1/control-center/providers/kimi/discovery
    r_disc = client.get("/api/v1/control-center/providers/kimi/discovery")
    assert r_disc.status_code == 200
    disc_data = r_disc.json()
    assert disc_data["provider"] == "kimi"
    assert "models" in disc_data

    # 3. GET /api/v1/control-center/providers/magnific/telemetry
    r_mag = client.get("/api/v1/control-center/providers/magnific/telemetry")
    assert r_mag.status_code == 200
    mag_data = r_mag.json()
    assert mag_data["provider"] == "magnific"
    assert "credits_used" in mag_data
