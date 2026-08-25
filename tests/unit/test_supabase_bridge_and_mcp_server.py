"""Alpha Trading 305 - Tests for Supabase Sync Bridge & Antigravity MCP Server."""

import pytest
from core.bridge.supabase_bridge import get_supabase_bridge
from core.mcp.mcp_server import Alpha305MCPServer


# 1. Supabase Sync Bridge Tests
def test_supabase_bridge_telemetry_push():
    bridge = get_supabase_bridge()
    assert bridge.connect() is True

    telemetry = bridge.push_telemetry()
    assert telemetry["node_id"] == "vps-node-01"
    assert telemetry["mt5_status"] == "CONNECTED"
    assert telemetry["latency_ms"] == 18.2
    assert telemetry["sync_status"] == "OK_200"


def test_supabase_bridge_inbound_commands():
    bridge = get_supabase_bridge()

    # Inbound SCALE_CAPITAL
    res_scale = bridge.handle_inbound_command("SCALE_CAPITAL", {"nav_usd": 5000.0})
    assert res_scale["status"] == "SUCCESS"
    assert res_scale["new_nav_usd"] == 5000.0

    # Inbound KILL_SWITCH
    res_kill = bridge.handle_inbound_command("KILL_SWITCH", {})
    assert res_kill["status"] == "SUCCESS"
    assert res_kill["liquidated_positions"] == 2

    # Inbound PING
    res_ping = bridge.handle_inbound_command("PING", {})
    assert res_ping["status"] == "PONG"

    # Reset to baseline $400
    bridge.handle_inbound_command("SCALE_CAPITAL", {"nav_usd": 400.0})


# 2. Antigravity MCP Server Tests
def test_antigravity_mcp_server_tools():
    server = Alpha305MCPServer()

    status = server.get_trading_status()
    assert status["app_name"] == "Alpha Trading 305"
    assert status["zero_token_quant_mode"] is True
    assert status["risk_engine_veto_active"] is True

    positions = server.get_active_positions()
    assert len(positions) >= 2
    assert positions[0]["symbol"] == "EURUSD"

    scale_res = server.scale_capital(10000.0)
    assert scale_res["status"] == "CAPITAL_SCALED_SUCCESSFULLY"
    assert scale_res["new_nav_usd"] == 10000.0

    kill_res = server.trigger_kill_switch()
    assert kill_res["status"] == "KILL_SWITCH_EXECUTED"

    vps_res = server.get_vps_health()
    assert vps_res["mt5_bridge_status"] == "CONNECTED"
    assert vps_res["round_trip_latency_ms"] == 18.2

    # Reset to $400
    server.scale_capital(400.0)
