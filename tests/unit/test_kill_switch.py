"""Unit tests for the Master Emergency Kill Switch."""

import pytest
from core.risk.kill_switch import MasterKillSwitch, kill_switch


@pytest.fixture(autouse=True)
def clean_kill_switch():
    kill_switch.reset_for_testing()
    yield
    kill_switch.reset_for_testing()


def test_kill_switch_initial_state():
    """Verify default initial state is operational."""
    assert not kill_switch.is_active
    status = kill_switch.get_status()
    assert status["is_active"] is False
    assert status["reason"] == "NORMAL_OPERATION"


def test_kill_switch_activation_and_deactivation():
    """Verify operator activation and deactivation flow."""
    status = kill_switch.activate("TEST_EMERGENCY", actor="RISK_LEAD")
    assert kill_switch.is_active is True
    assert status["is_active"] is True
    assert status["reason"] == "TEST_EMERGENCY"
    assert status["activated_by"] == "RISK_LEAD"
    assert status["audit_events_count"] == 1

    deact_status = kill_switch.deactivate("ALL_CLEAR", actor="SUPER_ADMIN")
    assert kill_switch.is_active is False
    assert deact_status["is_active"] is False
    assert deact_status["audit_events_count"] == 2


def test_kill_switch_prohibits_ai_agent_control():
    """Verify that AI agents and LLM callers are strictly denied permission."""
    with pytest.raises(PermissionError, match="AI Agents have zero authority"):
        kill_switch.activate("AGENT_PANIC", actor="MacroAgent_LLM")

    with pytest.raises(PermissionError, match="AI Agents have zero authority"):
        kill_switch.deactivate("AGENT_RESUME", actor="OpenAIAgent")


def test_kill_switch_emergency_handlers_execution():
    """Verify registered callbacks fire immediately upon activation."""
    calls = []

    def mock_cancellation_handler(reason: str, actor: str):
        calls.append((reason, actor))

    kill_switch.register_emergency_handler(mock_cancellation_handler)
    kill_switch.activate("FLASH_CRASH_PROTECTION", actor="OPERATOR_CLI")

    assert len(calls) == 1
    assert calls[0] == ("FLASH_CRASH_PROTECTION", "OPERATOR_CLI")
