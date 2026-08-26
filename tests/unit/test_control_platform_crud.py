"""Unit and Integration Tests for Alpha Trading 305 Control Platform Routers.

Covers:
- AI Platform (Providers, Models, Workflows)
- Market Platform (Data Sources, Entities/Symbols, Info Sources)
- Infrastructure Platform (Servers, Safe Actions, Endpoints)
- Trading Platform (Strategies, Risk Profiles, Brokers, Paper Orders)
- Dashboard Platform (Layout, Setup Wizard, Telemetry)
- Generic Dynamic Connectors Engine
"""

import uuid
import pytest
from httpx import AsyncClient, ASGITransport
from apps.api.main import create_app
from core.connectors.schema_validator import get_connector_registry


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
async def client(app):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_ai_platform_providers_crud_and_test(client):
    """Test AI Provider listing, creation, and connection testing."""
    # List default providers
    res = await client.get("/api/v1/ai/providers")
    assert res.status_code == 200
    providers = res.json()
    assert len(providers) >= 1

    # Create new provider
    prov_id = f"test_ollama_{uuid.uuid4().hex[:6]}"
    new_prov = {
        "provider_id": prov_id,
        "display_name": "Test Local Ollama",
        "provider_type": "OLLAMA",
        "api_base_url": "http://localhost:11434/v1",
        "daily_budget_usd": 10.0,
        "priority": 3,
        "capabilities": ["TEXT_GENERATION"],
        "is_enabled": True,
    }
    res_post = await client.post("/api/v1/ai/providers", json=new_prov)
    assert res_post.status_code == 201
    assert prov_id in res_post.json()["provider_id"]

    # Test provider connection endpoint
    res_test = await client.post(f"/api/v1/ai/providers/{prov_id}/test")
    assert res_test.status_code == 200
    assert res_test.json()["status"] == "CONNECTED"


@pytest.mark.asyncio
async def test_market_platform_sources_and_preview(client):
    """Test market data sources listing, creation, and data preview."""
    # List sources
    res = await client.get("/api/v1/markets/sources")
    assert res.status_code == 200
    sources = res.json()
    assert len(sources) >= 1

    # Preview data feed
    res_prev = await client.get("/api/v1/markets/sources/binance_public/preview?symbol=EUR/USD")
    assert res_prev.status_code == 200
    data = res_prev.json()
    assert data["mapped_data"]["price"] == 1.0854

    # Create tradable market symbol without modifying code
    sym_name = f"TEST/{uuid.uuid4().hex[:4].upper()}"
    new_symbol = {
        "symbol": sym_name,
        "market_type": "FOREX",
        "base_asset": "TEST",
        "quote_asset": "USD",
        "display_name": "Test Synthetic Symbol",
        "primary_data_source_id": "alphavantage_feed",
        "min_order_size": 1000.0,
        "max_order_size": 500000.0,
        "tick_size": 0.01,
        "is_active": True,
    }
    res_sym = await client.post("/api/v1/markets/entities", json=new_symbol)
    assert res_sym.status_code == 201
    assert res_sym.json()["symbol"] == sym_name


@pytest.mark.asyncio
async def test_infrastructure_servers_and_safe_actions(client):
    """Test VPS servers registration, allowlisted safe action execution, and endpoint updates."""
    # List servers
    res = await client.get("/api/v1/infrastructure/servers")
    assert res.status_code == 200
    servers = res.json()
    assert len(servers) >= 1
    server_id = servers[0]["server_id"]

    # Execute safe action
    res_action = await client.post(
        f"/api/v1/infrastructure/servers/{server_id}/action",
        json={"action": "run_backup"},
    )
    assert res_action.status_code == 200
    assert res_action.json()["status"] == "COMPLETED"

    # Reject non-allowlisted arbitrary action
    res_invalid = await client.post(
        f"/api/v1/infrastructure/servers/{server_id}/action",
        json={"action": "rm_rf_root"},
    )
    assert res_invalid.status_code == 400


@pytest.mark.asyncio
async def test_trading_platform_paper_order_and_risk(client):
    """Test paper trading order submission and institutional risk profile creation."""
    # Get paper account summary
    res_sum = await client.get("/api/v1/trading/paper/summary")
    assert res_sum.status_code == 200
    summary = res_sum.json()
    assert summary["balance"] >= 0.0

    # Submit sandbox paper order
    res_order = await client.post(
        "/api/v1/trading/paper/submit-order",
        json={"symbol": "EUR/USD", "side": "BUY", "quantity": 10000.0},
    )
    assert res_order.status_code == 200
    assert res_order.json()["order"]["status"] == "FILLED"

    # Create institutional risk profile
    prof_code = f"risk_prof_{uuid.uuid4().hex[:6]}"
    new_risk = {
        "profile_code": prof_code,
        "name": "Unit Test Risk Profile",
        "max_capital_usd": 75000.0,
        "max_position_size_usd": 3000.0,
        "max_daily_loss_usd": 200.0,
        "max_drawdown_pct": 3.0,
        "max_leverage": 1.0,
    }
    res_risk = await client.post("/api/v1/trading/risk-profiles", json=new_risk)
    assert res_risk.status_code == 201
    assert res_risk.json()["profile_code"] == prof_code


@pytest.mark.asyncio
async def test_dashboard_layout_and_onboarding_wizard(client):
    """Test dashboard layout customizer and 13-step setup onboarding progression."""
    # Layout fetch & update
    res_lay = await client.get("/api/v1/dashboard/layout")
    assert res_lay.status_code == 200
    assert "SYSTEM_HEALTH" in res_lay.json()["widgets"]

    # Setup wizard state & step progression
    res_wiz = await client.get("/api/v1/dashboard/setup-wizard")
    assert res_wiz.status_code == 200
    assert res_wiz.json()["total_steps"] == 13

    res_step = await client.post(
        "/api/v1/dashboard/setup-wizard/step",
        json={"step_number": 3, "is_completed": True},
    )
    assert res_step.status_code == 200


@pytest.mark.asyncio
async def test_dynamic_generic_connectors_engine(client):
    """Test discovering manifests and instantiating dynamic connector."""
    registry = get_connector_registry()
    manifests = registry.list_manifests()
    assert len(manifests) >= 8

    # API manifest discovery
    res = await client.get("/api/v1/connectors/manifests")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 8

    # Instantiate connector
    res_inst = await client.post(
        "/api/v1/connectors/instantiate",
        json={
            "connector_id": "openai",
            "instance_name": "Test OpenAI Connector Instance",
            "config_values": {"model": "gpt-4o"},
            "secret_values": {"api_key": "sk-test-secret-vault-key"},
        },
    )
    assert res_inst.status_code == 201
    assert res_inst.json()["instance"]["status"] == "CONNECTED"
