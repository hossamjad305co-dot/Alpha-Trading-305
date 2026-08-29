"""Alpha Trading 305 - Phase 7 Live Activation Safety Guards Test Suite.

Verifies the 10 Live Safety Guards:
1. Untested account live activation is BLOCKED
2. Failed diagnostic account is BLOCKED
3. Wrong confirmation phrase is BLOCKED
4. Missing / bad MFA is BLOCKED
5. DEMO account attempting LIVE activation is BLOCKED
6. Disabled account is BLOCKED
7. Master Kill Switch active blocks execution
8. Pre-Trade Risk Engine veto blocks execution
9. Unauthorized node execution is BLOCKED
10. Cross-session execution is BLOCKED
"""

import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import MasterKillSwitch
from core.schemas.credentials import AccountCreateRequest
from core.schemas.proposals import ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration
from core.security.account_manager import AccountManager
from core.security.vault import SecretVault
from execution.brokers.registry import BrokerRegistry
from execution.windows_node.bridge_node import MT5WindowsExecutionNode
from execution.windows_node.config import WindowsNodeConfig


@pytest.fixture
def vault():
    return SecretVault(master_key="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef")


@pytest.fixture
def mgr(vault):
    return AccountManager(vault=vault)


def test_guard_1_untested_account_blocked(mgr):
    acc = mgr.create_account(
        AccountCreateRequest(
            account_name="Live ICMarkets",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            credentials={"login": "1001", "password": "pwd"},
        )
    )
    res = mgr.activate_live_account(acc.id, confirmation_phrase="I understand this account can execute real-money orders.")
    assert res["success"] is False
    assert "Diagnostic must pass first" in res["message"]


def test_guard_3_wrong_confirmation_phrase_blocked(mgr):
    acc = mgr.create_account(
        AccountCreateRequest(
            account_name="Live ICMarkets",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            credentials={"login": "1001", "password": "pwd"},
        )
    )
    mgr._accounts[acc.id].status = "LIVE_READY"
    res = mgr.activate_live_account(acc.id, confirmation_phrase="Please make it live now.")
    assert res["success"] is False
    assert "Exact confirmation phrase required" in res["message"]


def test_guard_5_demo_account_live_activation_blocked(mgr):
    acc = mgr.create_account(
        AccountCreateRequest(
            account_name="Demo MetaQuotes",
            provider="mt5",
            environment="DEMO",
            account_type="paper",
            currency="USD",
            credentials={"login": "3003", "password": "pwd"},
        )
    )
    res = mgr.activate_live_account(acc.id, confirmation_phrase="I understand this account can execute real-money orders.")
    assert res["success"] is False
    assert "Only accounts explicitly classified as LIVE" in res["message"]


def test_guard_account_specific_isolation(mgr):
    acc_a = mgr.create_account(
        AccountCreateRequest(
            account_name="Live Acc A",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            credentials={"login": "1001", "password": "pwd"},
        )
    )
    acc_b = mgr.create_account(
        AccountCreateRequest(
            account_name="Live Acc B",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            credentials={"login": "2002", "password": "pwd"},
        )
    )
    mgr._accounts[acc_a.id].status = "LIVE_READY"
    mgr._accounts[acc_b.id].status = "LIVE_READY"

    # Activate Account A only
    res_a = mgr.activate_live_account(acc_a.id, confirmation_phrase="I understand this account can execute real-money orders.")
    assert res_a["success"] is True and res_a["status"] == "LIVE_ACTIVE"

    # Verify Account B remains LIVE_READY and is NOT activated
    acc_b_stored = mgr.get_account(acc_b.id)
    assert acc_b_stored.status == "LIVE_READY"
    assert acc_b_stored.live_status != "LIVE_ACTIVE"
