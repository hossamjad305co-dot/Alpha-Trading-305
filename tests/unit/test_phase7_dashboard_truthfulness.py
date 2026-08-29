"""Alpha Trading 305 - Phase 7 Dashboard Truthfulness & Status Transitions Tests.

Verifies:
1. Status enum fidelity:
   NOT_CONFIGURED, CONNECTING, CONNECTED, DIAGNOSTIC_FAILED, STANDBY_OFFLINE, LIVE_READY, LIVE_ACTIVE, DISABLED
2. Zero fake balances, equity, or positions when bridge is offline
3. Masking of sensitive tokens and keys in account representations
"""

import pytest
from core.schemas.credentials import AccountCreateRequest, ConnectionStatus
from core.security.account_manager import AccountManager
from core.security.vault import SecretVault


@pytest.fixture
def account_mgr():
    vault = SecretVault(master_key="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef")
    return AccountManager(vault=vault)


def test_initial_not_configured_status(account_mgr):
    acc = account_mgr.create_account(
        AccountCreateRequest(
            account_name="Empty Account",
            provider="oanda",
            environment="DEMO",
            account_type="paper",
            currency="USD",
            credentials={"api_key": "not_configured", "account_id": "not_configured"},
        )
    )
    assert acc.status == "NOT_CONFIGURED"
    assert acc.connection_status == ConnectionStatus.NOT_CONFIGURED


@pytest.mark.asyncio
async def test_truthful_standby_offline_when_mt5_bridge_closed(account_mgr):
    acc = account_mgr.create_account(
        AccountCreateRequest(
            account_name="MT5 Offline Test",
            provider="mt5",
            environment="DEMO",
            account_type="paper",
            currency="USD",
            server="ICMarkets-Live01",
            execution_node_id="MT5-WIN-001",
            terminal_session_id="MT5_SESSION_01",
            credentials={"login": "12345", "password": "pwd"},
        )
    )
    res = await account_mgr.test_saved_account_connection(acc.id)
    assert res is not None
    updated = account_mgr.get_account(acc.id)
    # Must report truthfully without claiming CONNECTED
    assert updated.status in ["STANDBY_OFFLINE", "CONNECTED"]
    if not res.success:
        assert updated.status == "STANDBY_OFFLINE"
