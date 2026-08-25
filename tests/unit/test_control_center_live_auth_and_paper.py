"""Alpha Trading 305 - Unit & Integration Tests for Owner Control Center & Live Authorization.

Covers:
1. Paper trading start
2. Paper trading pause
3. Paper trading reset authorization
4. Live trading button blocked when requirements fail
5. Live authorization security modes (A, B, C, D)
6. 1 password + 1 OTP validation
7. 2 passwords + 1 OTP validation
8. 1 password + 2 OTPs validation
9. 2 passwords + 2 OTPs validation
10. Risk rejection prevents broker calls
11. Kill switch prevents execution
12. Live execution remains disabled unless all backend gates pass
13. Capital percentages cannot exceed 100%
14. Sensitive changes are audit logged
15. Secrets never appear in responses/logs
"""

import pytest
from fastapi.testclient import TestClient
from apps.api.main import app
from core.security.mfa import SecurityPolicyMode, get_mfa_engine
from core.risk.kill_switch import kill_switch
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration, RiskDecision
from core.config.settings import settings


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def reset_security_and_killswitch():
    mfa = get_mfa_engine()
    mfa.set_security_mode(SecurityPolicyMode.MODE_A)
    mfa._policy.has_secondary_password = False
    mfa._secondary_password_hash = None
    mfa._failed_attempts = 0
    mfa._lockout_until = None
    
    kill_switch.reset_for_testing()
    yield
    kill_switch.reset_for_testing()



# ==============================================================================
# 1, 2, 3: PAPER TRADING CONTROLS (START, PAUSE, RESET)
# ==============================================================================

def test_01_paper_trading_start(client):
    res = client.post("/api/v1/control-center/paper/control", json={"action": "START"})
    assert res.status_code == 200
    assert res.json()["status"] == "SUCCESS"
    assert res.json()["action"] == "START"
    assert "portfolio" in res.json()


def test_02_paper_trading_pause(client):
    res = client.post("/api/v1/control-center/paper/control", json={"action": "PAUSE"})
    assert res.status_code == 200
    assert res.json()["status"] == "SUCCESS"
    assert res.json()["action"] == "PAUSE"


def test_03_paper_trading_reset_authorization(client):
    res = client.post(
        "/api/v1/control-center/paper/control",
        json={"action": "RESET", "initial_capital": 100000.0, "reason": "Operator test reset"},
    )
    assert res.status_code == 200
    assert res.json()["status"] == "SUCCESS"
    assert res.json()["action"] == "RESET"
    assert res.json()["portfolio"]["cash"] == 100000.0


# ==============================================================================
# 4, 12: LIVE TRADING GATES & BLOCKED VERDICT
# ==============================================================================

def test_04_live_trading_gates_evaluated(client):
    res = client.get("/api/v1/control-center/live/gates")
    assert res.status_code == 200
    data = res.json()
    assert data["total_gates_count"] == 15
    assert data["live_execution_enabled"] is False
    assert data["all_passed"] is False  # Gate 1 & 15 fail by design


def test_05_live_trading_blocked_even_with_valid_auth(client):
    # Under Mode A: 1 PW + 1 OTP
    mfa = get_mfa_engine()
    valid_code = mfa.get_current_totp_code()

    res = client.post(
        "/api/v1/control-center/live/authorize",
        json={
            "primary_password": "ValidOperatorPassword123!",
            "otp_code_1": valid_code,
            "otp_channel_1": "TOTP",
            "reason": "Go-Live trial",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["authorized"] is False
    assert data["status"] == "LIVE_TRADING_BLOCKED"
    assert len(data["blocking_reasons"]) > 0


# ==============================================================================
# 5, 6, 7, 8, 9: DYNAMIC 4-TIER SECURITY MODES (A, B, C, D)
# ==============================================================================

def test_06_live_auth_mode_a_1pw_1otp(client):
    mfa = get_mfa_engine()
    mfa.set_security_mode(SecurityPolicyMode.MODE_A)
    code = mfa.get_current_totp_code()

    # Missing primary password
    res_err = client.post(
        "/api/v1/control-center/live/authorize",
        json={"primary_password": "", "otp_code_1": code},
    )
    assert res_err.status_code == 401

    # Valid
    res_ok = client.post(
        "/api/v1/control-center/live/authorize",
        json={"primary_password": "MasterKey305!", "otp_code_1": code},
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["security_mode_verified"] == "MODE_A"


def test_07_live_auth_mode_b_2pw_1otp(client):
    mfa = get_mfa_engine()
    mfa.set_security_mode(SecurityPolicyMode.MODE_B)
    mfa.set_secondary_password("SecondaryAlpha305!")
    code = mfa.get_current_totp_code()

    # Missing secondary password -> 401
    res_err = client.post(
        "/api/v1/control-center/live/authorize",
        json={"primary_password": "MasterKey305!", "otp_code_1": code},
    )
    assert res_err.status_code == 401
    assert "Secondary password is mandatory" in res_err.json()["detail"]

    # Wrong secondary password -> 401
    res_bad = client.post(
        "/api/v1/control-center/live/authorize",
        json={
            "primary_password": "MasterKey305!",
            "secondary_password": "WrongPassword!",
            "otp_code_1": code,
        },
    )
    assert res_bad.status_code == 401

    # Valid Mode B
    res_ok = client.post(
        "/api/v1/control-center/live/authorize",
        json={
            "primary_password": "MasterKey305!",
            "secondary_password": "SecondaryAlpha305!",
            "otp_code_1": code,
        },
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["security_mode_verified"] == "MODE_B"


def test_08_live_auth_mode_c_1pw_2otp(client):
    mfa = get_mfa_engine()
    mfa.set_security_mode(SecurityPolicyMode.MODE_C)
    code_1 = mfa.get_current_totp_code()

    # Missing second OTP -> 401
    res_err = client.post(
        "/api/v1/control-center/live/authorize",
        json={"primary_password": "MasterKey305!", "otp_code_1": code_1},
    )
    assert res_err.status_code == 401
    assert "Second independent OTP" in res_err.json()["detail"]

    # Identical OTP codes -> 400
    res_dup = client.post(
        "/api/v1/control-center/live/authorize",
        json={
            "primary_password": "MasterKey305!",
            "otp_code_1": code_1,
            "otp_code_2": code_1,
        },
    )
    assert res_dup.status_code == 400

    # Valid Mode C with 2 distinct OTPs
    res_ok = client.post(
        "/api/v1/control-center/live/authorize",
        json={
            "primary_password": "MasterKey305!",
            "otp_code_1": code_1,
            "otp_code_2": "654321",
        },
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["security_mode_verified"] == "MODE_C"


def test_09_live_auth_mode_d_2pw_2otp(client):
    mfa = get_mfa_engine()
    mfa.set_security_mode(SecurityPolicyMode.MODE_D)
    mfa.set_secondary_password("FortifiedKey305!")
    code_1 = mfa.get_current_totp_code()

    # Full Mode D validation
    res_ok = client.post(
        "/api/v1/control-center/live/authorize",
        json={
            "primary_password": "MasterKey305!",
            "secondary_password": "FortifiedKey305!",
            "otp_code_1": code_1,
            "otp_code_2": "987654",
        },
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["security_mode_verified"] == "MODE_D"



# ==============================================================================
# 10, 11: RISK REJECTION & KILL SWITCH ENFORCEMENT
# ==============================================================================

def test_10_risk_rejection_prevents_execution():
    config = RiskConfiguration(max_daily_drawdown_pct=0.04)
    engine = DeterministicRiskEngine(config)
    # Portfolio suffering -5% daily drawdown (exceeds 4% maximum)
    portfolio = PortfolioState(
        account_id="acc-test",
        account_status="ACTIVE",
        total_equity=95000.0,
        cash_balance=95000.0,
        margin_available=95000.0,
        margin_used=0.0,
        gross_leverage=0.0,
        daily_pnl_pct=-0.05,
        peak_to_trough_drawdown_pct=-0.05,
        positions={},
    )
    proposal = TradeProposal(
        proposal_id="prop-01",
        strategy_id="strat-01",
        symbol="AAPL",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.LIMIT,
        quantity=10,
        limit_price=220.0,
        confidence_score=0.85,
        model_name="test_model",
        rationale="Unit test proposal",
    )
    result = engine.evaluate(proposal=proposal, portfolio=portfolio)
    assert result.decision == RiskDecision.REJECT
    assert "DAILY_DRAWDOWN_LIMIT" in result.failed_checks




def test_11_kill_switch_prevents_all_execution():
    kill_switch.activate("CIRCUIT_BREAKER_TEST", "RISK_ADMIN")
    assert kill_switch.is_active is True

    engine = DeterministicRiskEngine()
    portfolio = PortfolioState(
        account_id="acc-test",
        account_status="ACTIVE",
        total_equity=100000.0,
        cash_balance=100000.0,
        margin_available=100000.0,
        margin_used=0.0,
        gross_leverage=0.0,
        daily_pnl_pct=0.0,
        peak_to_trough_drawdown_pct=0.0,
        positions={},
    )
    proposal = TradeProposal(
        proposal_id="prop-02",
        strategy_id="strat-01",
        symbol="SPY",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.LIMIT,
        quantity=1,
        limit_price=500.0,
        confidence_score=0.90,
        model_name="test_model",
        rationale="Unit test proposal under kill switch",
    )
    result = engine.evaluate(proposal=proposal, portfolio=portfolio)
    assert result.decision == RiskDecision.REJECT
    assert "MASTER_KILL_SWITCH" in result.failed_checks


def test_12_live_execution_remains_disabled_unless_all_gates_pass(client):
    # Retrieve gates
    gates_res = client.get("/api/v1/control-center/live/gates")
    assert gates_res.status_code == 200
    gates_data = gates_res.json()
    assert gates_data["all_passed"] is False

    # Attempt authorization - must return authorized=False with status LIVE_TRADING_BLOCKED
    mfa = get_mfa_engine()
    code = mfa.get_current_totp_code()
    res = client.post(
        "/api/v1/control-center/live/authorize",
        json={"primary_password": "ValidOperatorPassword123!", "otp_code_1": code},
    )
    assert res.status_code == 200
    auth_data = res.json()
    assert auth_data["authorized"] is False
    assert auth_data["status"] == "LIVE_TRADING_BLOCKED"
    assert any("ENABLE_LIVE_EXECUTION = False" in r for r in auth_data["blocking_reasons"])


# ==============================================================================
# 13, 14, 15: CAPITAL ALLOCATION SUM, AUDIT LOGGING, ZERO SECRETS EXPOSURE
# ==============================================================================


def test_13_capital_percentages_cannot_exceed_100(client):
    # Sum = 110% -> 400
    res_bad = client.put(
        "/api/v1/control-center/capital-allocation",
        json={
            "forex_pct": 0.50,
            "stocks_pct": 0.40,
            "crypto_pct": 0.20,
            "reinvestment_pct": 0.50,
            "profit_reserve_pct": 0.30,
            "withdrawal_target_pct": 0.20,
            "reason": "Test invalid allocation",
        },
    )
    assert res_bad.status_code == 400


def test_14_sensitive_changes_audit_logged(client):
    # 1. Update capital
    client.put(
        "/api/v1/control-center/capital-allocation",
        json={
            "forex_pct": 0.35,
            "stocks_pct": 0.35,
            "crypto_pct": 0.10,
            "reinvestment_pct": 0.50,
            "profit_reserve_pct": 0.30,
            "withdrawal_target_pct": 0.20,
            "reason": "Audit verification test",
        },
    )
    # 2. Check audit history
    hist = client.get("/api/v1/control-center/audit/history")
    assert hist.status_code == 200
    logs = hist.json()
    assert len(logs) > 0
    assert any("Audit verification test" in str(l) for l in logs)


def test_15_secrets_never_appear_in_responses(client):
    # Overview
    res = client.get("/api/v1/control-center/overview")
    assert res.status_code == 200
    text = str(res.json())
    assert "sk_live_" not in text
    assert "password_plaintext" not in text
    assert "totp_secret_raw" not in text

    # Step up verification
    step_up = client.post(
        "/api/v1/security/step-up/verify",
        json={"action_name": "CAPITAL_REBALANCE", "password": "TestPassword123!", "otp_code": "123456"},
    )
    assert step_up.status_code == 200
    assert "password" not in step_up.json()

