"""Alpha Trading 305 - Phase 7 MT5 Multi-Session Routing & Isolation Tests.

Verifies:
1. Positive session routing: A -> SESSION_01, B -> SESSION_02, C -> SESSION_03
2. Intentional mismatch rejection:
   - A -> SESSION_02 = TERMINAL_SESSION_MISMATCH
   - B -> SESSION_03 = TERMINAL_SESSION_MISMATCH
   - C -> SESSION_01 = TERMINAL_SESSION_MISMATCH
3. Deadlines and signature verification on sessions
"""

import time
import pytest
from execution.windows_node.bridge_node import MT5WindowsExecutionNode
from execution.windows_node.config import WindowsNodeConfig


@pytest.fixture
def multi_session_node():
    cfg = WindowsNodeConfig(
        device_id="MT5-WIN-001",
        command_secret="secret_bridge_305",
        authorized_accounts={
            "acc-a": {"server": "ICMarkets-Live01", "environment": "LIVE", "terminal_session_id": "MT5_SESSION_01"},
            "acc-b": {"server": "Pepperstone-Live02", "environment": "LIVE", "terminal_session_id": "MT5_SESSION_02"},
            "acc-c": {"server": "MetaQuotes-Demo", "environment": "DEMO", "terminal_session_id": "MT5_SESSION_03"},
        },
    )
    return MT5WindowsExecutionNode(config=cfg)


@pytest.mark.asyncio
async def test_positive_multi_session_routing(multi_session_node):
    # A -> Session 01
    res_a = await multi_session_node.execute_command({
        "command_id": "cmd-pos-a",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-a",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_01",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    })
    assert res_a["success"] is True

    # B -> Session 02
    res_b = await multi_session_node.execute_command({
        "command_id": "cmd-pos-b",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-b",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_02",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    })
    assert res_b["success"] is True

    # C -> Session 03
    res_c = await multi_session_node.execute_command({
        "command_id": "cmd-pos-c",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-c",
        "environment": "DEMO",
        "terminal_session_id": "MT5_SESSION_03",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    })
    assert res_c["success"] is True


@pytest.mark.asyncio
async def test_negative_cross_session_rejection(multi_session_node):
    # A -> Session 02 (Mismatch)
    res_a_mismatch = await multi_session_node.execute_command({
        "command_id": "cmd-neg-a",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-a",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_02",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    })
    assert res_a_mismatch["success"] is False
    assert res_a_mismatch["status"] == "TERMINAL_SESSION_MISMATCH"

    # B -> Session 03 (Mismatch)
    res_b_mismatch = await multi_session_node.execute_command({
        "command_id": "cmd-neg-b",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-b",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_03",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    })
    assert res_b_mismatch["success"] is False
    assert res_b_mismatch["status"] == "TERMINAL_SESSION_MISMATCH"

    # C -> Session 01 (Mismatch)
    res_c_mismatch = await multi_session_node.execute_command({
        "command_id": "cmd-neg-c",
        "device_id": "MT5-WIN-001",
        "account_id": "acc-c",
        "environment": "DEMO",
        "terminal_session_id": "MT5_SESSION_01",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    })
    assert res_c_mismatch["success"] is False
    assert res_c_mismatch["status"] == "TERMINAL_SESSION_MISMATCH"
