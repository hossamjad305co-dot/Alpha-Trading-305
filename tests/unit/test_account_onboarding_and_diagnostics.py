"""Alpha Trading 305 - Phase 2 Broker Account Onboarding & Connection Diagnostics Test Suite.

Verifies:
1. AES-256-GCM encryption & masked credentials (zero plaintext leakage).
2. Binance SAPI restrictions inspection (/sapi/v1/account/apiRestrictions).
3. Security warning triggered when enableWithdrawals == True.
4. MetaTrader 5 truthful STANDBY_OFFLINE status when TCP port 5555 is unreachable.
5. Account State Machine transitions: NOT_CONFIGURED -> CREDENTIALS_STORED -> CONNECTED -> LIVE_READY -> LIVE_ACTIVE.
6. Agent Assignment to broker accounts.
7. Zero live order / zero demo order execution invariant during diagnostics.
8. 18-Point Live Readiness Gate evaluation against saved accounts.
"""

import pytest
import unittest.mock as mock
from datetime import datetime, timezone

from core.schemas.credentials import (
    AccountCreateRequest,
    AccountUpdateRequest,
    ConnectionStatus,
)
from core.security.vault import SecretVault
from core.security.account_manager import AccountManager
from core.security.connection_tester import UniversalConnectionTester
from core.execution.live_readiness_gate import LiveReadinessGate


@pytest.fixture
def vault():
    return SecretVault(master_key="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef")


@pytest.fixture
def account_mgr(vault):
    return AccountManager(vault=vault)


def test_binance_credential_vault_encryption_and_masking(account_mgr):
    """Test that Binance API key and Secret are encrypted with AES-256-GCM and never leaked in response."""
    req = AccountCreateRequest(
        account_name="Binance Primary Live Key",
        provider="binance",
        environment="LIVE",
        account_type="live",
        currency="USDT",
        credentials={
            "api_key": "vmPU990148124098124098124098124098124098124098124098124098123456",
            "api_secret": "abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789",
        },
        is_enabled=True,
    )

    resp = account_mgr.create_account(req, actor="OPERATOR_AUDIT_TEST")

    # Assert response contains only masked secrets
    assert resp.status == "CREDENTIALS_STORED"
    assert "vmPU" in resp.masked_identifier or "••••" in resp.masked_identifier
    assert resp.masked_credentials["api_secret"] != "abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789"
    assert "••••" in resp.masked_credentials["api_secret"]

    # Assert internal record has AES-256 encrypted payload, not plaintext
    stored_rec = account_mgr._accounts[resp.id]
    assert "vmPU990148" not in stored_rec.encrypted_credentials_payload
    assert "abcdef012345" not in stored_rec.encrypted_credentials_payload

    # Decrypt in isolated memory scope and verify integrity
    decrypted = account_mgr.get_account_credentials(resp.id)
    assert decrypted["api_key"] == "vmPU990148124098124098124098124098124098124098124098124098123456"
    assert decrypted["api_secret"] == "abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789"


@pytest.mark.asyncio
async def test_binance_sapi_restrictions_diagnostic_and_security_warning():
    """Test that Binance SAPI restrictions are inspected and enableWithdrawals=True triggers a SECURITY_WARNING."""
    tester = UniversalConnectionTester()

    mock_account_resp = {
        "canTrade": True,
        "accountType": "SPOT",
        "balances": [{"asset": "USDT", "free": "5000.00", "locked": "0.00"}],
    }

    mock_sapi_with_withdrawals = {
        "ipRestrict": True,
        "createTime": 1623827042000,
        "enableWithdrawals": True,  # UNSAFE!
        "enableFutures": True,
        "enableSpotAndMarginTrading": True,
    }

    with mock.patch("httpx.AsyncClient.get") as mock_get:
        # Mock time endpoint, account endpoint, sapi endpoint
        async def side_effect(url, headers=None):
            resp_mock = mock.MagicMock()
            if "/api/v3/time" in url:
                resp_mock.status_code = 200
                resp_mock.json.return_value = {"serverTime": 1700000000000}
            elif "/api/v3/account" in url:
                resp_mock.status_code = 200
                resp_mock.json.return_value = mock_account_resp
            elif "/sapi/v1/account/apiRestrictions" in url:
                resp_mock.status_code = 200
                resp_mock.json.return_value = mock_sapi_with_withdrawals
            return resp_mock

        mock_get.side_effect = side_effect

        res = await tester.test_connection(
            provider="binance",
            environment="LIVE",
            credentials={"api_key": "test_key_valid", "api_secret": "test_secret_valid"},
        )

        assert res.success is True
        assert res.status == ConnectionStatus.CONNECTED
        assert res.api_restrictions["enable_spot"] is True
        assert res.api_restrictions["enable_futures"] is True
        assert res.api_restrictions["enable_withdrawals"] is True
        assert res.api_restrictions["ip_restrict"] is True
        # Verify SECURITY_WARNING is flagged
        assert res.security_warning is not None
        assert "SECURITY_WARNING" in res.security_warning
        assert "withdrawal" in res.security_warning.lower()


@pytest.mark.asyncio
async def test_mt5_bridge_diagnostic_truthful_standby_offline():
    """Test that MT5 connection diagnostic truthfully reports STANDBY_OFFLINE when port 5555 is unreachable."""
    tester = UniversalConnectionTester()

    # Test against unreachable port
    res = await tester.test_connection(
        provider="mt5",
        environment="LIVE",
        credentials={
            "login": "50123984",
            "password": "test_password",
            "server": "ICMarkets-Live",
            "host": "127.0.0.1",
            "port": 5555,
        },
    )

    assert res.success is False
    assert res.status == ConnectionStatus.UNAVAILABLE
    assert "STANDBY_OFFLINE" in res.message or "unreachable" in res.message
    assert res.account_info.get("bridge_status") == "STANDBY_OFFLINE"


@pytest.mark.asyncio
async def test_account_state_machine_lifecycle(account_mgr):
    """Test full account state machine: NOT_CONFIGURED -> CREDENTIALS_STORED -> CONNECTED -> LIVE_READY -> LIVE_ACTIVE."""
    # 1. Create account
    req = AccountCreateRequest(
        account_name="Binance Real Key",
        provider="binance",
        environment="LIVE",
        account_type="live",
        currency="USDT",
        credentials={"api_key": "valid_key", "api_secret": "valid_secret"},
    )
    acc = account_mgr.create_account(req)
    assert acc.status == "CREDENTIALS_STORED"

    # 2. Test Connection (with safe permissions: enableWithdrawals=False)
    with mock.patch("httpx.AsyncClient.get") as mock_get:
        async def side_effect(url, headers=None):
            resp_mock = mock.MagicMock()
            if "/api/v3/time" in url:
                resp_mock.status_code = 200
                resp_mock.json.return_value = {"serverTime": 1700000000000}
            elif "/api/v3/account" in url:
                resp_mock.status_code = 200
                resp_mock.json.return_value = {"canTrade": True, "accountType": "SPOT", "balances": []}
            elif "/sapi/v1/account/apiRestrictions" in url:
                resp_mock.status_code = 200
                resp_mock.json.return_value = {
                    "ipRestrict": True,
                    "enableWithdrawals": False,  # SAFE!
                    "enableFutures": True,
                    "enableSpotAndMarginTrading": True,
                }
            return resp_mock

        mock_get.side_effect = side_effect

        test_res = await account_mgr.test_saved_account_connection(acc.id)
        assert test_res.success is True
        assert test_res.security_warning is None

        # Verify state transitioned to LIVE_READY
        updated_acc = account_mgr.get_account(acc.id)
        assert updated_acc.status == "LIVE_READY"

    # 3. Live Activation Guard (requires exact confirmation phrase)
    fail_act = account_mgr.activate_live_account(acc.id, confirmation_phrase="Wrong phrase")
    assert fail_act["success"] is False
    assert fail_act["status"] == "BLOCKED"

    success_act = account_mgr.activate_live_account(
        acc.id,
        actor="CHIEF_RISK_OFFICER",
        confirmation_phrase="I understand this account can execute real-money orders.",
    )
    assert success_act["success"] is True
    assert success_act["status"] == "LIVE_ACTIVE"

    active_acc = account_mgr.get_account(acc.id)
    assert active_acc.status == "LIVE_ACTIVE"
    assert active_acc.live_activated_at is not None


def test_agent_assignment_to_account(account_mgr):
    """Test assigning a subset of 166 agents to a broker account."""
    req = AccountCreateRequest(
        account_name="Forex MT5 Account",
        provider="mt5",
        environment="LIVE",
        credentials={"login": "12345", "password": "pwd", "server": "Broker-Demo"},
    )
    acc = account_mgr.create_account(req)
    assert len(acc.assigned_agents) == 0

    assigned_codes = ["FX-MAC-001", "FX-MAC-002", "FX-MAC-003", "FX-MAC-015"]
    updated = account_mgr.assign_agents(acc.id, assigned_codes, actor="HEAD_OF_EXECUTION")

    assert updated is not None
    assert updated.assigned_agents == assigned_codes
    assert len(updated.assigned_agents) == 4


@pytest.mark.asyncio
async def test_live_readiness_gate_with_saved_account(account_mgr):
    """Test 18-Point Live Readiness Gate against a saved broker account."""
    req = AccountCreateRequest(
        account_name="Binance Live Primary",
        provider="binance",
        environment="LIVE",
        credentials={"api_key": "live_key", "api_secret": "live_secret"},
    )
    acc = account_mgr.create_account(req)

    # Mock get_account_manager to return account_mgr with this account
    with mock.patch("core.execution.live_readiness_gate.get_account_manager", return_value=account_mgr):
        report = await LiveReadinessGate.evaluate_readiness(
            target_broker="binance",
            target_account_id=acc.id,
            target_environment="LIVE",
            operator_authenticated=True,
            mfa_verified=True,
        )

        assert report.total_gates == 18
        # Gate 3 should PASS because account is stored in vault
        g3 = next(g for g in report.gates if g.gate_id == "G03")
        assert g3.passed is True
        assert g3.status == "PASS"

        # Gate 4 should PASS because environment is LIVE
        g4 = next(g for g in report.gates if g.gate_id == "G04")
        assert g4.passed is True
        assert g4.status == "PASS"


def test_zero_order_execution_invariant(account_mgr):
    """Safety Invariant: Verify that creating and configuring accounts places exactly ZERO live or demo orders."""
    req = AccountCreateRequest(
        account_name="Binance Verification Key",
        provider="binance",
        environment="LIVE",
        credentials={"api_key": "test_key", "api_secret": "test_secret"},
    )
    acc = account_mgr.create_account(req)

    # Check audit log to ensure NO order execution action was ever recorded
    audit_logs = account_mgr.get_audit_logs()
    for log in audit_logs:
        assert "ORDER" not in log["action"]
        assert "TRADE" not in log["action"]
        assert "SUBMIT" not in log["action"]
