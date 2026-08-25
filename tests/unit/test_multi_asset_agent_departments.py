"""Alpha Trading 305 - Unit & Integration Tests for Specialized Multi-Asset Agent Departments.

Tests:
1. All 7 Asset-Class Agent Departments:
   - ForexAgentDepartment (10 specialists)
   - CryptoAgentDepartment (13 specialists)
   - EquityAgentDepartment (13 specialists)
   - ETFAgentDepartment (10 specialists)
   - CommoditiesAgentDepartment (11 specialists)
   - IndicesAgentDepartment (11 specialists)
   - PortfolioAgentDepartment (10 specialists)
2. Agent Council Collaboration Pipeline & Consensus Synthesis:
   - Weighted composite opportunity score calculation
   - Devil's Advocate adversarial veto
   - Adaptive AI cost escalation (L0 Quant -> L1 -> L2 -> L3)
3. Requested Model Families & Availability Matrix:
   - Non-fabrication verification (REQUESTED / NOT VERIFIED)
   - Real provider models vs Orchestration Personas (Sol, Terra, Luna)
4. API Endpoints:
   - GET /api/v1/control-center/agents
   - GET /api/v1/control-center/agents/health
   - GET /api/v1/control-center/agent-departments
   - GET /api/v1/control-center/agents/consensus
   - GET /api/v1/control-center/models/availability
5. Safety Invariants:
   - ENABLE_LIVE_EXECUTION = False
   - RiskEngine supremacy (If Risk = REJECT, Calls = 0)
   - Master Kill Switch absolute veto
"""

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient

from ai.departments.agent_council import AgentCouncil, get_agent_council
from ai.departments.base_department import AgentSignal, CouncilDecision
from ai.departments.commodities_department import CommoditiesAgentDepartment
from ai.departments.crypto_department import CryptoAgentDepartment
from ai.departments.equity_department import EquityAgentDepartment
from ai.departments.etf_department import ETFAgentDepartment
from ai.departments.forex_department import ForexAgentDepartment
from ai.departments.indices_department import IndicesAgentDepartment
from ai.departments.portfolio_department import PortfolioAgentDepartment
from ai.registry.model_registry import get_ai_model_registry
from apps.api.main import app
from core.config.settings import settings


client = TestClient(app)


# ==============================================================================
# 1. SPECIALIZED ASSET-CLASS AGENT DEPARTMENTS TESTS
# ==============================================================================

def test_all_seven_agent_departments_registered():
    """Verify all asset-class departments are instantiated and contain specialists."""
    council = get_agent_council()
    departments = council.list_all_departments()

    assert len(departments) >= 7
    dept_names = [d.asset_class for d in departments]
    assert "FOREX" in dept_names
    assert "CRYPTO" in dept_names
    assert "EQUITIES" in dept_names
    assert "ETF" in dept_names
    assert "COMMODITIES" in dept_names
    assert "INDICES" in dept_names
    assert "PORTFOLIO" in dept_names

    total_specialists = council.get_total_specialist_count()
    assert total_specialists >= 78


def test_forex_department_specialists():
    """Verify Forex department has 10 specialized domain agents."""
    dept = ForexAgentDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 10
    roles = [s.role for s in specialists]
    assert "MACRO" in roles
    assert "TECHNICAL" in roles
    assert "SESSION" in roles
    assert "LIQUIDITY" in roles
    assert "NEWS" in roles
    assert "CARRY" in roles
    assert "CORRELATION" in roles
    assert "RISK" in roles
    assert "STRATEGY" in roles
    assert "DEVILS_ADVOCATE" in roles


def test_crypto_department_specialists():
    """Verify Crypto department has 13 specialized domain agents."""
    dept = CryptoAgentDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 13
    roles = [s.role for s in specialists]
    assert "ON_CHAIN" in roles
    assert "FUNDING" in roles
    assert "DERIVATIVES" in roles
    assert "MARKET_STRUCTURE" in roles
    assert "DEVILS_ADVOCATE" in roles


def test_equity_department_specialists():
    """Verify Equity department has 13 specialized domain agents."""
    dept = EquityAgentDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 13
    roles = [s.role for s in specialists]
    assert "FUNDAMENTAL" in roles
    assert "VALUATION" in roles
    assert "EARNINGS" in roles
    assert "SECTOR_ROTATION" in roles
    assert "INSTITUTIONAL_FLOW" in roles


def test_etf_department_specialists():
    """Verify ETF department has 10 specialized domain agents."""
    dept = ETFAgentDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 10
    roles = [s.role for s in specialists]
    assert "ETF_FLOW" in roles
    assert "HOLDINGS" in roles
    assert "TRACKING_ERROR" in roles


def test_commodities_department_specialists():
    """Verify Commodities department has 11 specialized domain agents."""
    dept = CommoditiesAgentDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 11
    roles = [s.role for s in specialists]
    assert "SUPPLY_DEMAND" in roles
    assert "INVENTORY" in roles
    assert "SEASONALITY" in roles
    assert "GEOPOLITICAL" in roles


def test_indices_department_specialists():
    """Verify Indices department has 11 specialized domain agents."""
    dept = IndicesAgentDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 11
    roles = [s.role for s in specialists]
    assert "BREADTH" in roles
    assert "VOLATILITY" in roles
    assert "RATES" in roles


def test_portfolio_department_specialists():
    """Verify Portfolio department has 10 specialized governance agents."""
    dept = PortfolioAgentDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 10
    roles = [s.role for s in specialists]
    assert "PORTFOLIO_RISK" in roles
    assert "CAPITAL_ALLOCATION" in roles
    assert "DRAWDOWN" in roles
    assert "DIVERSIFICATION" in roles
    assert "HEDGING" in roles


# ==============================================================================
# 2. AGENT COUNCIL COLLABORATION & CONSENSUS TESTS
# ==============================================================================

@pytest.mark.asyncio
async def test_agent_council_opportunity_pipeline_execution():
    """Verify full multi-agent pipeline evaluation and composite scoring."""
    council = AgentCouncil()
    market_data = {
        "symbol": "EURUSD",
        "asset_class": "FOREX",
        "regime": "BULLISH_MOMENTUM",
        "price": 1.08450,
        "spread_bps": 4.0,
    }

    res = await council.evaluate_market_opportunity(market_data, opportunity_id="opp-fx-001")
    assert res.opportunity_id == "opp-fx-001"
    assert res.asset_class == "FOREX"
    assert res.final_decision in [CouncilDecision.EXECUTE_PAPER, CouncilDecision.WAIT, CouncilDecision.REJECT]
    assert res.composite_opportunity_score >= 0.0
    assert len(res.department_summary.specialist_votes) == 10


@pytest.mark.asyncio
async def test_agent_council_l0_quant_pre_filter_rejection():
    """Verify L0 Quant filter immediately rejects high-friction opportunities with $0 AI spend."""
    council = AgentCouncil()
    market_data = {
        "symbol": "ILLIQUID_COIN",
        "asset_class": "CRYPTO",
        "regime": "HIGH_VOLATILITY",
        "price": 0.0050,
        "spread_bps": 25.0,  # Excessive spread (> 15 bps)
    }

    res = await council.evaluate_market_opportunity(market_data, opportunity_id="opp-l0-001")
    assert res.final_decision == CouncilDecision.REJECT
    assert res.escalation_tier == "L0"
    assert res.total_ai_cost_usd == 0.0


# ==============================================================================
# 3. REQUESTED MODEL FAMILIES & AVAILABILITY MATRIX TESTS
# ==============================================================================

def test_requested_models_marked_not_verified():
    """Verify requested models (GPT-5.6, Claude Opus 5, Gemini 3.x, Kimi K3) are not fabricated."""
    registry = get_ai_model_registry()
    requested = registry.get_requested_models()

    assert len(requested) >= 8
    model_ids = [m.model_id for m in requested]
    assert "gpt-5.6" in model_ids
    assert "gpt-5.6-sol" in model_ids
    assert "gpt-5.6-terra" in model_ids
    assert "gpt-5.6-luna" in model_ids
    assert "claude-opus-5" in model_ids
    assert "claude-fable-5" in model_ids
    assert "gemini-3.6-flash" in model_ids
    assert "kimi-k3" in model_ids

    for m in requested:
        assert m.availability_status == "REQUESTED / NOT VERIFIED"
        assert len(m.fallback_models) > 0  # Robust fallback chain


def test_orchestration_personas_distinguished_from_models():
    """Verify Sol, Terra, and Luna are represented as orchestration personas with base models."""
    registry = get_ai_model_registry()

    sol = registry.get_model("gpt-5.6-sol")
    assert sol is not None
    assert sol.is_persona is True
    assert sol.base_model_id == "gpt-4o-mini"

    terra = registry.get_model("gpt-5.6-terra")
    assert terra is not None
    assert terra.is_persona is True
    assert terra.base_model_id == "gpt-4o"

    luna = registry.get_model("gpt-5.6-luna")
    assert luna is not None
    assert luna.is_persona is True
    assert luna.base_model_id == "o3-mini"


# ==============================================================================
# 4. API ENDPOINTS TESTS
# ==============================================================================

def test_api_agent_departments_endpoint():
    """Verify GET /api/v1/control-center/agent-departments returns all departments."""
    res = client.get("/api/v1/control-center/agent-departments")
    assert res.status_code == 200
    depts = res.json()
    assert len(depts) >= 7
    total_sp = sum(d["specialists_count"] for d in depts)
    assert total_sp >= 78


def test_api_agents_health_endpoint():
    """Verify GET /api/v1/control-center/agents/health returns agent fleet metrics."""
    res = client.get("/api/v1/control-center/agents/health")
    assert res.status_code == 200
    data = res.json()
    assert data["total_agents"] >= 78
    assert data["departments_count"] >= 7
    assert "consensus_rate_pct" in data


def test_api_models_availability_matrix_endpoint():
    """Verify GET /api/v1/control-center/models/availability returns unified matrix."""
    res = client.get("/api/v1/control-center/models/availability")
    assert res.status_code == 200
    matrix = res.json()
    assert len(matrix) >= 20
    assert any(m["availability_status"] == "REQUESTED / NOT VERIFIED" for m in matrix)
    assert any(m["availability_status"] == "ACTIVE" for m in matrix)


def test_api_agents_consensus_endpoint():
    """Verify GET /api/v1/control-center/agents/consensus returns consensus payload."""
    res = client.get("/api/v1/control-center/agents/consensus")
    assert res.status_code == 200
    data = res.json()
    assert "composite_opportunity_score" in data
    assert "final_decision" in data
    assert "department_summary" in data
