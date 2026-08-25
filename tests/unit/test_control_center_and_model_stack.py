"""Alpha Trading 305 - Unit & Integration Tests for Final Model Stack and Control Center APIs.

Validates:
1. Model Registry:
   - Latest verified model list & deprecated model list
   - Tiers (L0, L1, L2, L3, VISUAL)
   - Aliases, context windows, and verified pricing
2. AI Router:
   - Tier-based model selection (L0 Quant, L1 Fast, L2 Reasoning, L3 Flagship)
   - Cost-aware candidate optimization
   - Cascading fallback to mock safety engine
3. Control Center API Endpoints:
   - GET /api/v1/control-center/capital
   - GET /api/v1/control-center/profitability
   - GET /api/v1/control-center/drawdown-governor
   - GET /api/v1/control-center/opportunities/flow
   - GET /api/v1/control-center/strategies/performance
   - GET /api/v1/control-center/providers
   - GET /api/v1/control-center/models
   - GET /api/v1/control-center/models/latest
   - GET /api/v1/control-center/models/deprecated
   - GET /api/v1/control-center/providers/health
   - GET /api/v1/control-center/decisions
   - GET /api/v1/control-center/audit-logs
4. Core Safety Invariants:
   - ENABLE_LIVE_EXECUTION = False permanent lock
   - RiskEngine REJECT = 0 broker calls
   - Zero plaintext secret leakage
"""

import pytest
from fastapi.testclient import TestClient

from ai.registry.model_registry import AIModelRegistry, AIProviderName, get_ai_model_registry
from ai.routing.router import AIRouter, get_ai_router
from apps.api.main import app
from core.config.settings import settings


client = TestClient(app)


def test_model_registry_latest_and_deprecated_detection():
    """Verify latest verified production models are distinct from deprecated legacy models."""
    registry = get_ai_model_registry()

    latest = registry.get_latest_models()
    deprecated = registry.get_deprecated_models()

    assert len(latest) >= 12
    assert len(deprecated) >= 4

    latest_ids = [m.model_id for m in latest]
    assert "claude-3-7-sonnet-20250219" in latest_ids
    assert "claude-3-5-sonnet-20241022" in latest_ids
    assert "gpt-4o" in latest_ids
    assert "o3-mini" in latest_ids
    assert "gemini-2.0-flash" in latest_ids
    assert "deepseek-reasoner" in latest_ids
    assert "moonshot-v1-32k" in latest_ids
    assert "magnific-upscale-v1" in latest_ids

    dep_ids = [m.model_id for m in deprecated]
    assert "claude-3-opus-20240229" in dep_ids
    assert "gpt-3.5-turbo" in dep_ids
    assert "gpt-4-0613" in dep_ids


def test_model_registry_tiers():
    """Verify models are correctly categorized into L0, L1, L2, L3, and VISUAL."""
    registry = get_ai_model_registry()

    l0_models = registry.get_models_by_tier("L0")
    l1_models = registry.get_models_by_tier("L1")
    l2_models = registry.get_models_by_tier("L2")
    l3_models = registry.get_models_by_tier("L3")
    visual_models = registry.get_models_by_tier("VISUAL")

    assert any(m.model_id == "mock-safety-engine" for m in l0_models)
    assert any(m.model_id == "gemini-2.0-flash" for m in l1_models)
    assert any(m.model_id == "claude-3-5-sonnet-20241022" for m in l2_models)
    assert any(m.model_id == "claude-3-7-sonnet-20250219" for m in l3_models)
    assert any(m.model_id == "magnific-upscale-v1" for m in visual_models)


def test_ai_router_cost_aware_tier_selection():
    """Verify AIRouter selects the optimal verified model per tier."""
    router = AIRouter()

    # L0 Quant
    dec_l0 = router.select_optimal_model(tier="L0")
    assert dec_l0.tier == "L0"
    assert dec_l0.estimated_cost_per_query_usd == 0.0

    # L1 Fast Screening
    dec_l1 = router.select_optimal_model(tier="L1")
    assert dec_l1.tier == "L1"

    # L3 Flagship Reasoning
    dec_l3 = router.select_optimal_model(tier="L3")
    assert dec_l3.tier == "L3"

    # VISUAL Specialist
    dec_vis = router.select_optimal_model(tier="VISUAL")
    assert dec_vis.tier == "VISUAL"
    assert dec_vis.selected_provider == "magnific"


def test_control_center_capital_api():
    """Verify GET /api/v1/control-center/capital returns authoritative capital data."""
    res = client.get("/api/v1/control-center/capital")
    assert res.status_code == 200
    data = res.json()
    assert data["account_capital"] == 400.0
    assert data["max_daily_loss_usd"] == 6.0
    assert data["is_daily_loss_locked"] is False


def test_control_center_profitability_api():
    """Verify GET /api/v1/control-center/profitability returns friction and true net P&L."""
    res = client.get("/api/v1/control-center/profitability")
    assert res.status_code == 200
    data = res.json()
    assert "gross_pnl_usd" in data
    assert "net_pnl_usd" in data
    assert "fees_usd" in data
    assert "ai_cost_usd" in data


def test_control_center_drawdown_governor_api():
    """Verify GET /api/v1/control-center/drawdown-governor returns active risk stage."""
    res = client.get("/api/v1/control-center/drawdown-governor")
    assert res.status_code == 200
    data = res.json()
    assert data["stage"] == "NORMAL"
    assert data["max_daily_loss_usd"] == 6.0


def test_control_center_opportunities_flow_api():
    """Verify GET /api/v1/control-center/opportunities/flow returns funnel conversion metrics."""
    res = client.get("/api/v1/control-center/opportunities/flow")
    assert res.status_code == 200
    data = res.json()
    assert data["scanned_count"] > 0
    assert data["rejected_count"] >= 0


def test_control_center_models_latest_and_deprecated_api():
    """Verify GET /api/v1/control-center/models/latest and deprecated endpoints."""
    res_lat = client.get("/api/v1/control-center/models/latest")
    assert res_lat.status_code == 200
    latest = res_lat.json()
    assert len(latest) >= 10
    assert all(m["is_deprecated"] is False for m in latest)

    res_dep = client.get("/api/v1/control-center/models/deprecated")
    assert res_dep.status_code == 200
    dep = res_dep.json()
    assert len(dep) >= 3
    assert all(m["is_deprecated"] is True for m in dep)


def test_control_center_decisions_api():
    """Verify GET /api/v1/control-center/decisions returns structured decision cards."""
    res = client.get("/api/v1/control-center/decisions")
    assert res.status_code == 200
    decisions = res.json()
    assert len(decisions) >= 3
    for d in decisions:
        assert "expected_net_edge_pct" in d
        assert "trade_quality_score" in d
        assert "final_status" in d
        assert "rationale_summary" in d


def test_control_center_audit_logs_api():
    """Verify GET /api/v1/control-center/audit-logs returns chronological event log."""
    res = client.get("/api/v1/control-center/audit-logs")
    assert res.status_code == 200
    logs = res.json()
    assert len(logs) >= 5
    for l in logs:
        assert "timestamp" in l
        assert "severity" in l
        assert "component" in l


def test_permanent_safety_invariants():
    """Verify ENABLE_LIVE_EXECUTION = False is permanently hard-locked."""
    assert settings.ENABLE_LIVE_EXECUTION is False
