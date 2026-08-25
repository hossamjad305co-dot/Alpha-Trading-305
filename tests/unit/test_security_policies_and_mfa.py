"""Alpha Trading 305 - Unit & Integration Tests for Security, MFA & Control Center Policies."""

import pytest
from fastapi.testclient import TestClient
from apps.api.main import create_app
from core.security.mfa import (
    MultiFactorAuthEngine,
    OTPChannel,
    SecurityPolicyMode,
    get_mfa_engine,
)
from core.security.vault import SecretVault


@pytest.fixture
def client():
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def mfa():
    # Fresh MFA engine instance for testing
    vault = SecretVault("test-vault-key-32chars-for-mfa!!")
    return MultiFactorAuthEngine(vault=vault)


# ==============================================================================
# 1. CORE MFA ENGINE TESTS
# ==============================================================================

def test_default_security_policy(mfa):
    policy = mfa.get_policy()
    assert policy.mode == SecurityPolicyMode.MODE_A
    assert policy.password_count_required == 1
    assert policy.otp_count_required == 1
    assert policy.has_secondary_password is False
    assert policy.is_locked_out is False
    assert policy.remaining_recovery_codes_count == 8


def test_4_security_policy_modes(mfa):
    # Mode A: 1 Password + 1 OTP
    p_a = mfa.set_security_mode(SecurityPolicyMode.MODE_A)
    assert p_a.password_count_required == 1
    assert p_a.otp_count_required == 1

    # Mode B: 2 Passwords + 1 OTP
    p_b = mfa.set_security_mode(SecurityPolicyMode.MODE_B)
    assert p_b.password_count_required == 2
    assert p_b.otp_count_required == 1

    # Mode C: 1 Password + 2 OTPs
    p_c = mfa.set_security_mode(SecurityPolicyMode.MODE_C)
    assert p_c.password_count_required == 1
    assert p_c.otp_count_required == 2

    # Mode D: 2 Passwords + 2 OTPs
    p_d = mfa.set_security_mode(SecurityPolicyMode.MODE_D)
    assert p_d.password_count_required == 2
    assert p_d.otp_count_required == 2


def test_secondary_password_lifecycle(mfa):
    assert mfa.verify_secondary_password("arbitrary_pass") is False
    
    # Set valid secondary password
    mfa.set_secondary_password("Alpha305SecurityKey!")
    assert mfa.get_policy().has_secondary_password is True
    
    # Verify correct vs incorrect
    assert mfa.verify_secondary_password("Alpha305SecurityKey!") is True
    assert mfa.verify_secondary_password("WrongPassword123!") is False


def test_totp_generation_and_verification(mfa):
    bundle = mfa.get_totp_enrollment_bundle()
    assert bundle.secret_base32 is not None
    assert "otpauth://totp/AlphaTrading305:operator" in bundle.provisioning_uri

    # Generate current code and verify
    code = mfa.generate_current_totp()
    assert len(code) == 6
    assert mfa.verify_totp(code) is True
    assert mfa.verify_totp("000000") is False


def test_multi_channel_otp_dispatch_and_verification(mfa):
    # Test SMS channel
    res = mfa.send_channel_otp(OTPChannel.SMS, "+15551234567")
    assert res["status"] == "SENT"
    test_code = res["_test_code"]
    assert test_code is not None
    
    # Verify correct code
    assert mfa.verify_channel_otp(OTPChannel.SMS, test_code) is True
    # Re-using code should fail (single-use)
    assert mfa.verify_channel_otp(OTPChannel.SMS, test_code) is False


def test_recovery_codes_consumption(mfa):
    policy = mfa.get_policy()
    assert policy.remaining_recovery_codes_count == 8

    # Generate new batch
    codes = mfa.generate_new_recovery_codes()
    assert len(codes) == 8
    target_code = codes[0]

    # Verify and consume code
    assert mfa.verify_recovery_code(target_code) is True
    # Consuming again should fail
    assert mfa.verify_recovery_code(target_code) is False
    assert mfa.get_policy().remaining_recovery_codes_count == 7


def test_lockout_mechanism(mfa):
    mfa._policy.max_failed_attempts = 3
    
    # 2 failed attempts
    mfa.verify_totp("111111")
    mfa.verify_totp("222222")
    assert mfa.get_policy().is_locked_out is False

    # 3rd failed attempt triggers lockout
    with pytest.raises(RuntimeError) as exc_info:
        mfa.verify_totp("333333")
    assert "Account locked out" in str(exc_info.value)
    assert mfa.get_policy().is_locked_out is True


# ==============================================================================
# 2. API ENDPOINT INTEGRATION TESTS
# ==============================================================================

def test_security_policy_endpoints(client):
    # GET policy
    res = client.get("/api/v1/security/policy")
    assert res.status_code == 200
    data = res.json()
    assert data["mode"] in ["MODE_A", "MODE_B", "MODE_C", "MODE_D"]
    assert "password_count_required" in data

    # PUT policy to MODE_D
    put_res = client.put(
        "/api/v1/security/policy",
        json={
            "mode": "MODE_D",
            "enabled_channels": ["TOTP", "EMAIL", "SMS"],
            "primary_channel": "TOTP",
            "secondary_channel": "EMAIL",
            "otp_expiration_seconds": 300,
            "max_failed_attempts": 5,
            "lockout_duration_minutes": 15,
            "reason": "Test unit mode D switch",
        },
    )
    assert put_res.status_code == 200
    updated = put_res.json()
    assert updated["mode"] == "MODE_D"
    assert updated["password_count_required"] == 2
    assert updated["otp_count_required"] == 2


def test_secondary_password_api(client):
    # Set secondary password
    set_res = client.post(
        "/api/v1/security/password-secondary/set",
        json={"new_secondary_password": "InstitutionalKey305!"},
    )
    assert set_res.status_code == 200
    assert set_res.json()["status"] == "SUCCESS"

    # Verify secondary password
    v_res = client.post(
        "/api/v1/security/password-secondary/verify",
        json={"secondary_password": "InstitutionalKey305!"},
    )
    assert v_res.status_code == 200
    assert v_res.json()["status"] == "VERIFIED"


def test_control_center_extended_endpoints(client):
    # 1. AI config
    ai_res = client.get("/api/v1/control-center/ai-config")
    assert ai_res.status_code == 200
    assert "primary_provider" in ai_res.json()

    ai_put = client.put(
        "/api/v1/control-center/ai-config",
        json={
            "primary_provider": "anthropic",
            "secondary_provider": "openai",
            "fallback_provider": "mock",
            "daily_token_limit": 500000,
            "daily_cost_budget_usd": 15.0,
            "role_assignments": {"MACRO": "anthropic", "TECHNICAL": "openai"},
        },
    )
    assert ai_put.status_code == 200
    assert ai_put.json()["primary_provider"] == "anthropic"

    # 2. News sources
    news_res = client.get("/api/v1/control-center/news-sources")
    assert news_res.status_code == 200
    assert len(news_res.json()["sources"]) > 0

    # 3. Notifications
    notif_res = client.get("/api/v1/control-center/notifications")
    assert notif_res.status_code == 200
    assert notif_res.json()["telegram_enabled"] is True

    # 4. Preferences
    pref_res = client.get("/api/v1/control-center/preferences")
    assert pref_res.status_code == 200
    assert pref_res.json()["base_currency"] == "USD"

    # 5. Paper Control
    paper_res = client.post(
        "/api/v1/control-center/paper/control",
        json={"action": "START"},
    )
    assert paper_res.status_code == 200
    assert paper_res.json()["status"] == "SUCCESS"


def test_ai_capital_allocation_recommendations(client):
    # 1. Fetch AI recommendation
    res = client.get("/api/v1/control-center/capital-allocation/ai-recommendation")
    assert res.status_code == 200
    data = res.json()
    assert "recommended_partitions" in data
    assert "reasoning" in data
    assert data["confidence_score"] > 0.80

    # 2. Apply AI recommendation
    apply_res = client.post(
        "/api/v1/control-center/capital-allocation/apply-ai-recommendation",
        json={
            "trading_allocation_pct": 0.35,
            "strategic_investment_pct": 0.40,
            "cash_reserve_pct": 0.20,
            "emergency_buffer_pct": 0.05,
            "reason": "Test unit apply recommendation",
        },
    )
    assert apply_res.status_code == 200
    applied_data = apply_res.json()
    assert applied_data["status"] == "APPLIED"
    assert applied_data["partitions"]["trading_allocation_pct"] == 0.35


def test_ai_provider_9_roles_configuration(client):
    roles = {
        "MARKET_ANALYST": "openai",
        "MACRO_ANALYST": "openai",
        "NEWS_SENTIMENT_ANALYST": "gemini",
        "RISK_ANALYST": "anthropic",
        "PORTFOLIO_ANALYST": "anthropic",
        "TRADING_STRATEGIST": "deepseek",
        "INVESTMENT_STRATEGIST": "openai",
        "DEVILS_ADVOCATE": "anthropic",
        "SUPERVISOR": "openai",
    }
    put_res = client.put(
        "/api/v1/control-center/ai-config",
        json={
            "primary_provider": "openai",
            "secondary_provider": "anthropic",
            "fallback_provider": "mock",
            "daily_token_limit": 1000000,
            "daily_cost_budget_usd": 25.0,
            "role_assignments": roles,
        },
    )
    assert put_res.status_code == 200
    assert len(put_res.json()["role_assignments"]) == 9
    assert put_res.json()["role_assignments"]["TRADING_STRATEGIST"] == "deepseek"

