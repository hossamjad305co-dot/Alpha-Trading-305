"""Unit and Integration Tests for Trading Velocity Control, Execution Policy, Configuration Risk Meter, and Adaptive AI Swarm Orchestrator."""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from datetime import datetime, timezone

from apps.api.main import app
from core.database.session import get_db_session
from core.execution.execution_policy import (
    ExecutionPolicyEngine,
    get_execution_policy_engine,
)
from core.schemas.execution_policy import (
    ConfigurationRiskLevel,
    TradingTempo,
    TradingVelocityConfig,
)
from core.risk.configuration_risk import calculate_configuration_risk
from core.risk.deterministic_engine import DeterministicRiskEngine, risk_engine
from core.risk.kill_switch import kill_switch
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, PositionState, RiskConfiguration, RiskDecision
from ai.orchestration.swarm_orchestrator import (
    AISwarmMode,
    AdaptiveAISwarmOrchestrator,
    SwarmResourceLimits,
    get_ai_swarm_orchestrator,
)
from ai.registry.model_registry import AIModelRegistry, get_ai_model_registry
from execution.mock.mock_broker import MockBroker
from execution.order_manager import OrderManager


@pytest.fixture(autouse=True)
def reset_invariants():
    """Reset singletons and execution trackers before each test."""
    kill_switch.reset_for_testing()
    ep = get_execution_policy_engine()
    ep.reset_for_testing()
    yield
    kill_switch.reset_for_testing()
    ep.reset_for_testing()


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


# ==============================================================================
# 1. TRADING VELOCITY & EXECUTION POLICY TESTS
# ==============================================================================

def test_execution_policy_max_concurrent_positions():
    """Verify max concurrent positions limit blocks new position creation."""
    config = TradingVelocityConfig(max_concurrent_positions=2, min_entry_interval_sec=0)
    engine = ExecutionPolicyEngine(config)

    # Portfolio already has 2 open positions
    portfolio = PortfolioState(
        positions={
            "AAPL": PositionState(symbol="AAPL", quantity=10.0, entry_price=150.0, current_price=155.0),
            "MSFT": PositionState(symbol="MSFT", quantity=5.0, entry_price=300.0, current_price=310.0),
        }
    )

    # Propose 3rd position (NVDA)
    proposal = TradeProposal(
        symbol="NVDA",
        side=ProposalSide.BUY,
        quantity=5.0,
        limit_price=120.0,
        strategy_id="strat-01",
        confidence=0.85,
    )

    decision = engine.evaluate_proposal(proposal, portfolio, market_price=120.0)
    assert decision.allowed is False
    assert "MAX_CONCURRENT_POSITIONS" in decision.violated_limits


def test_execution_policy_max_concurrent_orders():
    """Verify max concurrent orders limit blocks when open order count is exceeded."""
    config = TradingVelocityConfig(max_concurrent_orders=3, min_entry_interval_sec=0)
    engine = ExecutionPolicyEngine(config)

    portfolio = PortfolioState(open_orders_count=3)
    proposal = TradeProposal(
        symbol="EUR_USD",
        side=ProposalSide.BUY,
        quantity=1000.0,
        limit_price=1.0850,
        strategy_id="strat-fx",
        confidence=0.85,
    )

    decision = engine.evaluate_proposal(proposal, portfolio, market_price=1.0850)
    assert decision.allowed is False
    assert "MAX_CONCURRENT_ORDERS" in decision.violated_limits


def test_execution_policy_hourly_and_daily_trade_limits():
    """Verify hourly and daily frequency limits throttle execution."""
    config = TradingVelocityConfig(max_trades_per_hour=2, max_trades_per_day=5, min_entry_interval_sec=0)
    engine = ExecutionPolicyEngine(config)
    portfolio = PortfolioState()

    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        strategy_id="strat-01",
        confidence=0.85,
    )

    # First trade
    d1 = engine.evaluate_proposal(proposal, portfolio, market_price=150.0)
    assert d1.allowed is True
    engine.record_execution()

    # Second trade
    d2 = engine.evaluate_proposal(proposal, portfolio, market_price=150.0)
    assert d2.allowed is True
    engine.record_execution()

    # Third trade in same hour -> Blocked
    d3 = engine.evaluate_proposal(proposal, portfolio, market_price=150.0)
    assert d3.allowed is False
    assert "MAX_TRADES_PER_HOUR" in d3.violated_limits


def test_execution_policy_minimum_entry_interval():
    """Verify minimum entry interval prevents burst clustering."""
    config = TradingVelocityConfig(min_entry_interval_sec=30)
    engine = ExecutionPolicyEngine(config)
    portfolio = PortfolioState()

    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        strategy_id="strat-01",
        confidence=0.85,
    )

    # First execution records timestamp
    engine.record_execution()

    # Immediate second proposal within 30s -> Blocked
    decision = engine.evaluate_proposal(proposal, portfolio, market_price=150.0)
    assert decision.allowed is False
    assert "MIN_ENTRY_INTERVAL" in decision.violated_limits


def test_execution_policy_confidence_and_rr_thresholds():
    """Verify low AI confidence and unfavorable risk/reward are filtered."""
    config = TradingVelocityConfig(min_ai_confidence_pct=75.0, min_expected_risk_reward=2.0, min_entry_interval_sec=0)
    engine = ExecutionPolicyEngine(config)
    portfolio = PortfolioState()

    # Proposal with 60% confidence
    p_low_conf = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        strategy_id="strat-01",
        confidence=0.60,
    )
    d1 = engine.evaluate_proposal(p_low_conf, portfolio, market_price=150.0)
    assert d1.allowed is False
    assert "MIN_AI_CONFIDENCE" in d1.violated_limits

    # Proposal with poor R:R (Target: $152, Stop: $148 -> R:R = 2 / 2 = 1.0 < 2.0)
    p_low_rr = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        stop_loss_price=148.0,
        take_profit_price=152.0,
        strategy_id="strat-01",
        confidence=0.85,
    )
    d2 = engine.evaluate_proposal(p_low_rr, portfolio, market_price=150.0)
    assert d2.allowed is False
    assert "MIN_RISK_REWARD" in d2.violated_limits


def test_execution_policy_asset_class_limits():
    """Verify asset-class specific limits (e.g. disabled Commodities or Crypto cap)."""
    config = TradingVelocityConfig(min_entry_interval_sec=0)
    engine = ExecutionPolicyEngine(config)
    portfolio = PortfolioState()

    # Commodities is disabled by default
    p_comm = TradeProposal(
        symbol="XAU_USD",
        asset_class="COMMODITY",
        side=ProposalSide.BUY,
        quantity=1.0,
        limit_price=2400.0,
        strategy_id="strat-gold",
        confidence=0.85,
    )
    d_comm = engine.evaluate_proposal(p_comm, portfolio, market_price=2400.0)
    assert d_comm.allowed is False
    assert "COMMODITIES_DISABLED" in d_comm.violated_limits


# ==============================================================================
# 2. CONFIGURATION RISK SCORING MODEL TESTS
# ==============================================================================

def test_configuration_risk_calculation_levels():
    """Verify deterministic scoring maps properly to LOW, MODERATE, HIGH, EXTREME."""
    # Conservative config -> LOW risk
    cfg_low = TradingVelocityConfig(
        tempo=TradingTempo.CONSERVATIVE,
        max_concurrent_positions=5,
        max_trades_per_hour=2,
        max_trades_per_day=8,
        min_entry_interval_sec=300,
        min_ai_confidence_pct=85.0,
        min_expected_risk_reward=2.50,
        max_active_capital_deployment_pct=25.0,
        max_portfolio_exposure_pct=20.0,
    )
    r_low = calculate_configuration_risk(cfg_low)
    assert r_low.level == ConfigurationRiskLevel.LOW
    assert r_low.score < 25.0
    assert r_low.requires_warning is False

    # Aggressive config -> HIGH or EXTREME risk
    cfg_agg = TradingVelocityConfig(
        tempo=TradingTempo.AGGRESSIVE,
        max_concurrent_positions=45,
        max_trades_per_hour=30,
        max_trades_per_day=120,
        min_entry_interval_sec=10,
        min_ai_confidence_pct=55.0,
        min_expected_risk_reward=1.20,
        max_active_capital_deployment_pct=90.0,
        max_portfolio_exposure_pct=85.0,
    )
    r_agg = calculate_configuration_risk(cfg_agg)
    assert r_agg.level in (ConfigurationRiskLevel.HIGH, ConfigurationRiskLevel.EXTREME)
    assert r_agg.score >= 50.0
    assert r_agg.requires_warning is True


# ==============================================================================
# 3. ADAPTIVE AI SWARM ORCHESTRATOR & DYNAMIC SCALING TESTS
# ==============================================================================

def test_ai_swarm_fixed_vs_adaptive_scaling():
    """Verify dynamic agent pool scaling under normal vs high-volatility regimes."""
    orch = AdaptiveAISwarmOrchestrator(mode=AISwarmMode.FIXED)
    plan_fixed = orch.get_role_scaling_plan({"indicators": {"rsi_14": 50.0}}, "SIDEWAYS_LOW_VOL")
    assert plan_fixed["MARKET_ANALYST"] == 1
    assert plan_fixed["DEVILS_ADVOCATE"] == 1

    # Switch to Adaptive mode under High Volatility
    orch.mode = AISwarmMode.ADAPTIVE
    plan_adaptive = orch.get_role_scaling_plan({"indicators": {"rsi_14": 50.0}}, "HIGH_VOLATILITY_CHOPPY")
    assert plan_adaptive["MARKET_ANALYST"] >= 2
    assert plan_adaptive["NEWS_SENTIMENT_ANALYST"] >= 2
    assert plan_adaptive["DEVILS_ADVOCATE"] >= 2


def test_ai_swarm_hard_resource_limits_enforced():
    """Verify agent scaling strictly respects max_parallel_agents and max_agents_per_role."""
    limits = SwarmResourceLimits(max_parallel_agents=8, max_agents_per_role=2)
    orch = AdaptiveAISwarmOrchestrator(mode=AISwarmMode.MAXIMUM_INTELLIGENCE, limits=limits)

    plan = orch.get_role_scaling_plan({"indicators": {"rsi_14": 80.0}}, "HIGH_VOLATILITY_CHOPPY")
    total_agents = sum(plan.values())
    assert total_agents <= 8
    for role, count in plan.items():
        assert count <= 2


@pytest.mark.asyncio
async def test_ai_swarm_parallel_execution_and_telemetry():
    """Verify parallel debate execution completes without exceptions and updates telemetry."""
    orch = AdaptiveAISwarmOrchestrator(mode=AISwarmMode.ADAPTIVE)
    result = await orch.execute_parallel_debate(
        asset="AAPL",
        market_data={
            "price": 180.0,
            "macro": {"cpi_yoy": 2.6, "net_liquidity_trend": "EXPANDING"},
            "indicators": {"rsi_14": 62.0, "supertrend_direction": "BULLISH", "ema_20": 178.0},
            "fundamentals": {"revenue_growth_yoy": 15.0, "operating_margin": 28.0},
            "sentiment": {"news_sentiment_score": 0.70},
        },
        regime="BULL_TRENDING",
    )

    assert "synthesis" in result
    assert "round_1_theses" in result
    assert len(result["round_1_theses"]) >= 3
    assert result["telemetry"]["daily_tokens_used"] > 0
    assert result["telemetry"]["average_latency_ms"] > 0


# ==============================================================================
# 4. AI MODEL REGISTRY & ROLE ROUTING TESTS
# ==============================================================================

def test_ai_model_registry_and_extensible_routing():
    """Verify central model registry lists foundation models and updates role routing."""
    registry = AIModelRegistry()
    models = registry.list_models()
    assert len(models) >= 8

    # Verify 9 specialist roles exist in default routing
    routing = registry.get_role_routing()
    assert "MARKET_ANALYST" in routing
    assert "MACRO_ANALYST" in routing
    assert "NEWS_SENTIMENT_ANALYST" in routing
    assert "RISK_ANALYST" in routing
    assert "PORTFOLIO_ANALYST" in routing
    assert "TRADING_STRATEGIST" in routing
    assert "INVESTMENT_STRATEGIST" in routing
    assert "DEVILS_ADVOCATE" in routing
    assert "SUPERVISOR" in routing

    # Update routing for Market Analyst
    updated = registry.update_role_routing("MARKET_ANALYST", "gpt-4o", "gemini-2.0-flash")
    assert updated.primary_model_id == "gpt-4o"
    assert updated.fallback_model_id == "gemini-2.0-flash"


# ==============================================================================
# 5. ORDER MANAGER & PIPELINE INVARIANT INTEGRATION
# ==============================================================================

def test_risk_reject_strictly_prevents_broker_routing():
    """Verify RISK REJECT = ZERO BROKER API CALLS remains immutable with execution policy."""
    broker = MockBroker()
    # Configure authorized strategies strictly to strat-whitelisted
    risk = DeterministicRiskEngine(RiskConfiguration(authorized_strategies=["strat-whitelisted"]))
    ep = ExecutionPolicyEngine(TradingVelocityConfig(min_entry_interval_sec=0))
    om = OrderManager(risk_engine_instance=risk, broker_instance=broker, execution_policy_instance=ep)
    portfolio = PortfolioState(total_equity=100000.0)

    # Propose trade with unauthorized strategy -> Risk Reject
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=100.0,
        strategy_id="strat-unauthorized",
        confidence=0.85,
    )

    result = om.submit_proposal(proposal, portfolio, market_price=100.0)
    assert result["success"] is False
    assert broker.received_order_count == 0


def test_kill_switch_strictly_prevents_execution():
    """Verify Master Kill Switch immediately halts execution regardless of velocity."""
    kill_switch.trip("Emergency unit test halt")
    broker = MockBroker()
    om = OrderManager(broker_instance=broker)
    portfolio = PortfolioState()

    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=1.0,
        limit_price=100.0,
        strategy_id="strat-01",
        confidence=0.90,
    )

    result = om.submit_proposal(proposal, portfolio, market_price=100.0)
    assert result["success"] is False
    assert broker.received_order_count == 0


# ==============================================================================
# 6. REST API INTEGRATION ENDPOINTS
# ==============================================================================

@pytest.mark.asyncio
async def test_api_trading_velocity_endpoints(client: AsyncClient):
    """Verify GET and PUT /api/v1/control-center/trading-velocity."""
    # GET
    res = await client.get("/api/v1/control-center/trading-velocity")
    assert res.status_code == 200
    data = res.json()
    assert "tempo" in data
    assert "configuration_risk" in data

    # PUT
    payload = {
        "tempo": "ACTIVE",
        "max_concurrent_positions": 25,
        "max_concurrent_orders": 12,
        "max_trades_per_hour": 15,
        "max_trades_per_day": 50,
        "min_entry_interval_sec": 45,
        "min_ai_confidence_pct": 68.0,
        "min_expected_risk_reward": 1.70,
        "max_active_capital_deployment_pct": 70.0,
        "max_portfolio_exposure_pct": 65.0,
        "reason": "Test tempo update",
    }
    put_res = await client.put("/api/v1/control-center/trading-velocity", json=payload)
    assert put_res.status_code == 200
    put_data = put_res.json()
    assert put_data["status"] == "SUCCESS"
    assert put_data["config"]["tempo"] == "ACTIVE"


@pytest.mark.asyncio
async def test_api_ai_swarm_and_routing_endpoints(client: AsyncClient):
    """Verify AI swarm status, model listing, routing matrix, and telemetry."""
    # GET /ai/swarm
    s_res = await client.get("/api/v1/control-center/ai/swarm")
    assert s_res.status_code == 200
    assert "swarm_mode" in s_res.json()

    # GET /ai/models
    m_res = await client.get("/api/v1/control-center/ai/models")
    assert m_res.status_code == 200
    assert m_res.json()["total_models"] >= 8

    # GET /ai/routing
    r_res = await client.get("/api/v1/control-center/ai/routing")
    assert r_res.status_code == 200
    assert r_res.json()["roles_count"] >= 9

    # PUT /ai/routing
    r_put = await client.put(
        "/api/v1/control-center/ai/routing",
        json={"role": "DEVILS_ADVOCATE", "primary_model_id": "claude-3-5-sonnet-20241022", "fallback_model_id": "o3-mini"},
    )
    assert r_put.status_code == 200
    assert r_put.json()["status"] == "SUCCESS"

    # GET /ai/telemetry
    t_res = await client.get("/api/v1/control-center/ai/telemetry")
    assert t_res.status_code == 200
    assert "average_latency_ms" in t_res.json()


@pytest.mark.asyncio
async def test_api_paper_velocity_experiment(client: AsyncClient):
    """Verify isolated paper velocity experiment doesn't touch the official 30-day benchmark."""
    res = await client.post(
        "/api/v1/control-center/paper/experiment",
        json={"experiment_tempo": "ACTIVE", "simulation_cycles": 50, "initial_capital": 100000.0},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "SUCCESS"
    assert data["official_benchmark_preserved"] is True
    assert "Day 18 / 30" in data["official_benchmark_status"]
    assert data["results"]["simulated_trades"] > 0
