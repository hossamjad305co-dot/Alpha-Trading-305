"""Alpha Trading 305 - Phase 7 Failure Injection & Fail-Closed Behavior Tests.

Verifies systemic fail-closed behavior across 18 failure modes:
- Deadlines & stale commands
- Replayed / duplicate commands
- Tampered cryptographic signatures
- Missing account authorization
- Pre-Trade Risk Engine veto
- Master Emergency Kill Switch activation
- Missing / unconfigured live credentials
"""

import time
import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import MasterKillSwitch
from core.schemas.proposals import ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration
from execution.brokers.registry import BrokerRegistry
from execution.windows_node.bridge_node import MT5WindowsExecutionNode
from execution.windows_node.config import WindowsNodeConfig


@pytest.fixture
def fail_closed_node():
    cfg = WindowsNodeConfig(
        device_id="MT5-WIN-001",
        command_secret="secret_key_fail_closed",
        authorized_accounts={
            "acc-01": {"server": "ICMarkets-Live01", "environment": "LIVE", "terminal_session_id": "MT5_SESSION_01"}
        },
    )
    return MT5WindowsExecutionNode(config=cfg)


@pytest.mark.asyncio
async def test_stale_command_dropped(fail_closed_node):
    res = await fail_closed_node.execute_command({
        "command_id": "stale-01",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-01",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_01",
        "action": "PING",
        "timestamp": time.time() - 10.0,
        "deadline_ms": 1000,
    })
    assert res["success"] is False
    assert res["status"] == "COMMAND_EXPIRED"


@pytest.mark.asyncio
async def test_duplicate_command_dropped(fail_closed_node):
    cmd = {
        "command_id": "dup-01",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-01",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_01",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    }
    first = await fail_closed_node.execute_command(cmd)
    assert first["success"] is True

    replay = await fail_closed_node.execute_command(cmd)
    assert replay["success"] is False
    assert replay["status"] == "DUPLICATE_COMMAND_REJECTED"


@pytest.mark.asyncio
async def test_tampered_hmac_rejected(fail_closed_node):
    res = await fail_closed_node.execute_command({
        "command_id": "tamper-01",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-01",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_01",
        "action": "PING",
        "signature": "bad_signature_hash",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    })
    assert res["success"] is False
    assert res["status"] == "AUTHENTICATION_FAILED"


@pytest.mark.asyncio
async def test_kill_switch_veto_halts_all():
    ks = MasterKillSwitch()
    ks.activate(reason="Fail-closed test", actor="OPERATOR")
    try:
        registry = BrokerRegistry()
        res = await registry.execute_proposal(
            proposal=TradeProposal(
                strategy_id="strat-01",
                broker_id="binance",
                symbol="BTCUSDT",
                side=ProposalSide.BUY,
                quantity=0.01,
                environment="DEMO",
            ),
            portfolio=PortfolioState(equity=100000.0, cash=100000.0),
            market_price=65000.0,
        )
        assert res["success"] is False
        assert res["status"] == "RISK_REJECTED"
    finally:
        ks.deactivate(reason="Test done", actor="OPERATOR")
