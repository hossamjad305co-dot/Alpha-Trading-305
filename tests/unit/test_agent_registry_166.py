"""Alpha Trading 305 - Unit Test Suite for 166-Agent Architecture & Topology."""

import pytest
from core.agents.registry_service import get_agent_registry_service, AgentRegistryService

def test_166_agents_total_count():
    """Verify that exactly 166 specialist agents are registered."""
    svc = get_agent_registry_service()
    agents = svc.list_all_agents()
    assert len(agents) == 166, f"Expected 166 agents, found {len(agents)}"

def test_deterministic_agent_codes():
    """Verify deterministic stable codes (e.g. FX-MAC-001 ... PRT-DEV-166)."""
    svc = get_agent_registry_service()
    agents = svc.list_all_agents()
    
    # Check uniqueness of all 166 agent codes
    codes = [a.agent_code for a in agents]
    assert len(set(codes)) == 166, "Duplicate agent codes detected!"
    
    # Check numeric sequence from 1 to 166
    ids = [a.numeric_id for a in agents]
    assert ids == list(range(1, 167)), "Non-continuous agent numeric sequence!"
    
    # Check first and last agent identity
    assert agents[0].agent_code == "FX-MAC-001"
    assert agents[0].asset_class == "FOREX"
    assert "MACRO" in agents[0].role.upper()
    
    assert agents[-1].numeric_id == 166
    assert agents[-1].asset_class == "PORTFOLIO"

def test_architectural_layers():
    """Verify all 6 architectural layers are properly assigned."""
    svc = get_agent_registry_service()
    agents = svc.list_all_agents()
    
    layers = {a.layer for a in agents}
    expected_layers = {
        "DATA_INGESTION",
        "SIGNAL_ANALYSIS",
        "RISK_EVALUATION",
        "STRATEGY_EXECUTION",
        "PORTFOLIO_COORDINATION",
        "MASTER_SUPERVISOR",
    }
    assert layers == expected_layers

def test_topology_graph_generation():
    """Verify full graph topology with nodes, directed edges, and overview metrics."""
    svc = get_agent_registry_service()
    graph = svc.get_topology_graph()
    
    assert graph.total_agents == 166
    assert len(graph.nodes) == 166
    assert len(graph.edges) > 166  # Directed inter-agent dependencies
    assert graph.departments_count == 13
    assert graph.system_overview["trading_mode"] == "DEMO / SANDBOX ONLY"
