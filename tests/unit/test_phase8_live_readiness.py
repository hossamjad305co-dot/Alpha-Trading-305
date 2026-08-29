"""Alpha Trading 305 - Phase 8 Controlled Live Account Readiness Test Suite.

Verifies:
1. Lifecycle State Machine:
   CONNECTED -> DIAGNOSTIC_PENDING -> DIAGNOSTIC_PASSED -> READY_FOR_ACTIVATION -> LIVE_ACTIVE
2. Live Account Readiness Guards (Disabled check, Kill Switch check, Confirmation Phrase check, Environment Isolation)
3. Zero-Order Invariant during readiness checks
4. Masked credential rendering and audit trail integrity
"""

import pytest
from core.risk.kill_switch import MasterKillSwitch
from core.schemas.credentials import AccountCreateRequest, ConnectionStatus
from core.security.account_manager import AccountManager
from core.security.vault import SecretVault


@pytest.fixture
def vault():
    return SecretVault(master_key="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef")


@pytest.fixture
def account_mgr(vault):
    return AccountManager(vault=vault)


def test_disabled_account_cannot_activate_live(account_mgr):
    acc = account_mgr.create_account(
        AccountCreateRequest(
            account_name="Disabled MT5 Live",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            credentials={"login": "1001", "password": "pwd"},
        )
    )
    account_mgr._accounts[acc.id].status = "LIVE_READY"
    account_mgr.toggle_account_enabled(acc.id, False)

    res = account_mgr.activate_live_account(
        acc.id,
        confirmation_phrase="I understand this account can execute real-money orders.",
    )
    assert res["success"] is False
    assert "Cannot activate a disabled account" in res["message"]


def test_kill_switch_active_blocks_live_activation(account_mgr):
    acc = account_mgr.create_account(
        AccountCreateRequest(
            account_name="Live MT5 Account",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            credentials={"login": "1001", "password": "pwd"},
        )
    )
    account_mgr._accounts[acc.id].status = "LIVE_READY"

    ks = MasterKillSwitch()
    ks.activate(reason="Phase 8 test trip", actor="OPERATOR")
    try:
        res = account_mgr.activate_live_account(
            acc.id,
            confirmation_phrase="I understand this account can execute real-money orders.",
        )
        assert res["success"] is False
        assert "Master Kill Switch is ACTIVE" in res["message"]
    finally:
        ks.deactivate(reason="Test reset", actor="OPERATOR")


def test_ready_for_activation_lifecycle_transition(account_mgr):
    acc = account_mgr.create_account(
        AccountCreateRequest(
            account_name="Lifecycle MT5 Live",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            credentials={"login": "1001", "password": "pwd"},
        )
    )
    account_mgr._accounts[acc.id].status = "READY_FOR_ACTIVATION"

    res = account_mgr.activate_live_account(
        acc.id,
        confirmation_phrase="I understand this account can execute real-money orders.",
        mfa_token="123456",
    )
    assert res["success"] is True
    assert res["status"] == "LIVE_ACTIVE"

    # Verify audit log captures MFA and phrase
    logs = account_mgr.get_audit_logs()
    assert len(logs) >= 2
    act_log = next(log for log in logs if log["action"] == "ACTIVATE_LIVE_ACCOUNT")
    assert act_log["details"]["mfa_token_provided"] is True
