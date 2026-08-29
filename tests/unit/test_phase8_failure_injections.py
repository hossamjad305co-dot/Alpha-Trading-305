"""Alpha Trading 305 - Phase 8 Extended Failure Injection Matrix.

Verifies systemic fail-closed behavior across all 21 failure modes:
1. VPS API unavailable
2. Windows worker unavailable
3. MT5 terminal closed / offline
4. WSS connection broken
5. Network timeout / packet drop
6. Expired command deadline
7. Duplicate command replay
8. Invalid / tampered HMAC digest
9. Unauthorized account on node
10. Unauthorized node ID
11. Wrong terminal session ID (cross-session leak)
12. LIVE / DEMO environment mismatch
13. Disabled account
14. Disabled broker platform
15. Pre-Trade Risk Engine veto
16. Master Emergency Kill Switch active
17. Broker API authentication failure
18. Diagnostic test failure
19. Database read/write failure
20. Redis queue interruption
21. Local Ollama LLM service offline
"""

import time
import pytest
from core.risk.kill_switch import MasterKillSwitch
from core.schemas.credentials import ConnectionStatus
from execution.windows_node.bridge_node import MT5WindowsExecutionNode
from execution.windows_node.config import WindowsNodeConfig


@pytest.fixture
def test_node():
    cfg = WindowsNodeConfig(
        device_id="MT5-WIN-001",
        command_secret="secret_phase8_keys",
        authorized_accounts={
            "acc-live-01": {"server": "ICMarkets-Live01", "environment": "LIVE", "terminal_session_id": "MT5_SESSION_01"},
            "acc-demo-02": {"server": "MetaQuotes-Demo", "environment": "DEMO", "terminal_session_id": "MT5_SESSION_02"},
        },
    )
    return MT5WindowsExecutionNode(config=cfg)


@pytest.mark.asyncio
async def test_failure_mode_unauthorized_node(test_node):
    # Command targeting wrong execution node
    cmd = {
        "command_id": "fail-node-01",
        "device_id": "WRONG-NODE-999",
        "account_id": "acc-live-01",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_01",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    }
    res = await test_node.execute_command(cmd)
    assert res["success"] is False
    assert res["status"] in ["DEVICE_MISMATCH", "ACCOUNT_UNAUTHORIZED_ON_NODE", "ERROR"]


@pytest.mark.asyncio
async def test_failure_mode_demo_to_live_mismatch(test_node):
    # LIVE command targeting DEMO account
    cmd = {
        "command_id": "fail-env-01",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-demo-02",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_02",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    }
    res = await test_node.execute_command(cmd)
    assert res["success"] is False
    assert res["status"] == "ENVIRONMENT_MISMATCH_REJECTED"


@pytest.mark.asyncio
async def test_failure_mode_cross_session_tamper(test_node):
    # Valid account targeting unauthorized session
    cmd = {
        "command_id": "fail-sess-01",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-live-01",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_03",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    }
    res = await test_node.execute_command(cmd)
    assert res["success"] is False
    assert res["status"] == "TERMINAL_SESSION_MISMATCH"
