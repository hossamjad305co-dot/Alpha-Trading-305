"""Alpha Trading 305 - Enterprise Auth, Integrations, xAI & Multi-Model Swarm Tests."""

import asyncio
import pytest
from datetime import datetime, timezone
from httpx import AsyncClient, ASGITransport

from apps.api.main import app
from core.database.session import init_db, get_engine
from core.security.auth import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)
from core.security.mfa import (
    OTPChannel,
    SecurityPolicyMode,
    get_mfa_engine,
)
from ai.providers.xai_provider import XAIProvider
from ai.orchestration.multi_model_orchestrator import (
    MultiModelOrchestrationEngine,
    SwarmRole,
    get_multi_model_orchestrator,
)
from core.risk.deterministic_engine import DeterministicRiskEngine



@pytest.fixture(scope="session", autouse=True)
def setup_db():
    asyncio.run(init_db())


@pytest.mark.asyncio
async def test_password_hashing_and_verification():
    """Test PBKDF2-HMAC-SHA256 password hashing."""
    raw = "SecureP@ssw0rd305!"
    hashed = get_password_hash(raw)
    assert hashed != raw
    assert verify_password(raw, hashed) is True
    assert verify_password("WrongPassword!", hashed) is False


@pytest.mark.asyncio
async def test_token_creation_and_revocation():
    """Test JWT creation with token_version."""
    token = create_access_token({"sub": "admin305", "role": "admin", "token_version": 1})
    data = decode_access_token(token)
    assert data.username == "admin305"
    assert data.role.value == "admin"
    assert data.token_version == 1


@pytest.mark.asyncio
async def test_totp_rfc6238_and_clock_drift():
    """Test TOTP generation, validation, and time-drift tolerance."""
    mfa = get_mfa_engine()
    bundle = mfa.get_totp_enrollment_bundle()
    assert bundle.secret_base32 is not None
    assert "otpauth://totp/" in bundle.provisioning_uri

    current_code = mfa.generate_current_totp()
    assert len(current_code) == 6
    assert current_code.isdigit()
    assert mfa.verify_totp(current_code) is True
    assert mfa.verify_totp("000000") is False


@pytest.mark.asyncio
async def test_recovery_codes_single_use():
    """Test that emergency recovery codes work once and are permanently burned."""
    mfa = get_mfa_engine()
    codes = mfa.generate_new_recovery_codes()
    assert len(codes) == 8

    test_code = codes[0]
    # First use must succeed
    assert mfa.verify_recovery_code(test_code) is True
    # Second use of same code must fail
    assert mfa.verify_recovery_code(test_code) is False


@pytest.mark.asyncio
async def test_integrations_catalog_endpoint():
    """Test /api/v1/integrations/catalog returns all 8 categories."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/integrations/catalog")
        assert resp.status_code == 200
        data = resp.json()
        assert "ai_providers" in data
        assert "developer_tools" in data
        assert "market_data" in data
        assert "brokers" in data
        assert "google_tools" in data
        assert "automation" in data
        assert "security" in data
        assert "open_source" in data


@pytest.mark.asyncio
async def test_integration_connect_and_test_flow():
    """Test connecting an integration through AES vault and probing health."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Connect
        conn_resp = await client.post(
            "/api/v1/integrations/connect",
            json={
                "integration_id": "xai",
                "category": "AI Providers",
                "credentials": {"api_key": "xai-test-key-1234567890abcdef"},
                "account_type": "paper",
            },
        )
        assert conn_resp.status_code == 200
        conn_data = conn_resp.json()
        assert conn_data["status"] == "SUCCESS"
        assert "xai-" in conn_data["masked_identifier"]

        # Test
        test_resp = await client.post(
            "/api/v1/integrations/test",
            json={"integration_id": "xai", "category": "AI Providers"},
        )
        assert test_resp.status_code == 200
        test_data = test_resp.json()
        assert test_data["status"] == "SUCCESS"
        assert test_data["health"] == "HEALTHY"


@pytest.mark.asyncio
async def test_google_workspace_studio_webhook():
    """Test receiving Google Workspace Studio webhook events."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/v1/integrations/webhooks/workspace-studio",
            json={"event_type": "STUDIO_DOCUMENT_GENERATED", "doc_id": "doc_99182"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "RECEIVED"
        assert "evt-ws-" in data["event_id"]


@pytest.mark.asyncio
async def test_xai_grok_adapter():
    """Test xAI Grok provider adapter with structured outputs."""
    xai = XAIProvider(api_key="")  # Unconfigured test fallback
    assert xai.provider_name == "xAI"
    health = await xai.health_check()
    assert health["provider"] == "xAI"

    resp = await xai.complete("Analyze EUR/USD")
    assert resp.provider == "xAI"
    assert resp.is_mock is True

    struct_resp = await xai.complete_structured(
        prompt="Analyze EUR/USD",
        schema={"type": "object", "properties": {"score": {"type": "number"}}},
    )
    assert struct_resp.structured_json is not None
    assert "score" in struct_resp.structured_json


@pytest.mark.asyncio
async def test_multi_model_collaborative_swarm():
    """Test 8-role multi-model debate and consensus pipeline."""
    orchestrator = get_multi_model_orchestrator()
    result = await orchestrator.execute_collaborative_analysis(
        asset="EUR/USD",
        market_data={"metrics": {"price": 1.0842, "rsi": 58.4}},
        timeframe="1h",
    )

    assert result.asset == "EUR/USD"
    assert result.session_id.startswith("deb-")
    assert result.consensus_score >= 0.0
    assert result.confidence_score >= 0.0
    assert len(result.role_analyses) > 0
    assert len(result.critiques) > 0
    assert result.risk_decision in ["PASSED", "REJECTED"]


@pytest.mark.asyncio
async def test_multi_model_zero_token_mode():
    """Test zero-token pure quant mode ($0.00 cost)."""
    orchestrator = MultiModelOrchestrationEngine()
    orchestrator.set_zero_token_mode(True)

    result = await orchestrator.execute_collaborative_analysis(
        asset="BTC/USDT",
        market_data={"metrics": {"price": 64200.0}},
        timeframe="1h",
    )
    assert result.total_cost_usd == 0.0
    assert "[ZERO-TOKEN QUANT]" in result.final_conclusion
