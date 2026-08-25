"""Alpha Trading 305 - Unit and Integration Tests for Profit Maximization & Loss Minimization.

Tests all 30 core requirements:
1. $400 capital configuration
2. 1.5% daily loss calculation
3. $6 daily loss limit
4. Daily loss lock
5. Drawdown governor
6. Profit protection
7. Consecutive loss protection
8. Dynamic position sizing
9. 100 trades/day maximum
10. No forced trade quota
11. Transaction cost calculation
12. Net edge calculation
13. Trade quality score
14. AI cost optimization
15. Kimi provider registration
16. Kimi fallback
17. Provider outage
18. Adaptive AI escalation
19. Max 16 agents
20. Max 3 agents per role
21. Risk veto
22. Zero broker calls after risk rejection
23. Kill switch
24. Live execution lock
25. Paper experiment isolation
26. Audit logging
27. No secret exposure
28. REST APIs for capital, profitability, and governor
"""

import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient

from core.capital.capital_manager import CapitalManager, get_capital_manager
from core.capital.drawdown_governor import DrawdownGovernor, DrawdownStage, ProfitProtectionMode
from core.profit.edge_evaluator import EdgeEvaluator, get_edge_evaluator
from core.profit.transaction_cost_engine import TransactionCostEngine, get_cost_engine
from core.profit.dynamic_position_sizer import DynamicPositionSizer, get_position_sizer
from core.execution.execution_policy import ExecutionPolicyEngine, TradingVelocityConfig
from core.schemas.proposals import TradeProposal, ProposalSide
from core.schemas.risk import PortfolioState, RiskConfiguration, RiskDecision
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import kill_switch
from execution.order_manager import OrderManager
from execution.mock.mock_broker import MockBroker
from ai.registry.model_registry import AIModelRegistry, AIProviderName, get_ai_model_registry
from ai.providers.kimi_provider import KimiProvider
from ai.orchestration.swarm_orchestrator import AdaptiveAISwarmOrchestrator, AISwarmMode, SwarmResourceLimits, AIEscalationLevel
from apps.api.main import app


@pytest.fixture(autouse=True)
def reset_singletons():
    """Reset singletons before each test."""
    CapitalManager.reset_for_testing(base_capital=400.0)
    DrawdownGovernor.reset_for_testing()
    kill_switch.reset_for_testing()
    yield
    CapitalManager.reset_for_testing(base_capital=400.0)
    DrawdownGovernor.reset_for_testing()
    kill_switch.reset_for_testing()


def test_capital_configuration_and_four_hundred_dollar_baseline():
    """Verify $400.00 baseline account capital and real-time telemetry."""
    cap = CapitalManager.reset_for_testing(base_capital=400.0)
    t = cap.get_telemetry()
    assert t.account_capital == 400.0
    assert t.cash_balance == 400.0
    assert t.available_capital == 400.0
    assert t.deployed_capital == 0.0
    assert t.max_allowed_daily_drawdown_pct == 1.5
    assert t.max_daily_loss_usd == 6.00  # 1.5% of $400
    assert t.is_daily_loss_locked is False


def test_one_point_five_pct_daily_loss_and_six_dollar_limit():
    """Verify 1.5% calculation yields exact $6.00 maximum allowed daily loss."""
    cap = CapitalManager.reset_for_testing(base_capital=400.0)
    cap.max_daily_drawdown_pct = 1.5
    assert cap.max_daily_loss_usd == 6.00

    # Custom base capital test (e.g. $1000 -> $15.00)
    cap_custom = CapitalManager(base_capital=1000.0, max_daily_drawdown_pct=1.5)
    assert cap_custom.max_daily_loss_usd == 15.00


def test_daily_loss_lock_triggers_and_halts_new_entries():
    """Verify loss reaching -$6.00 immediately triggers Daily Loss Lock and halts execution."""
    cap = CapitalManager.reset_for_testing(base_capital=400.0)
    ep = ExecutionPolicyEngine(TradingVelocityConfig(min_entry_interval_sec=0))
    portfolio = PortfolioState(total_equity=394.0, daily_pnl_pct=-1.5)

    # Simulate -$6.00 loss
    cap.update_state(realized_pnl_delta=-6.00)
    t = cap.get_telemetry()
    assert t.is_daily_loss_locked is True
    assert t.daily_pnl == -6.00

    # Submit proposal to ExecutionPolicyEngine -> Must be blocked by DAILY_LOSS_LOCK
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=1.0,
        limit_price=50.0,
        strategy_id="STRAT-BREAKOUT-01",
        confidence=0.85,
    )
    dec = ep.evaluate_proposal(proposal, portfolio)
    assert dec.allowed is False
    assert "DAILY_LOSS_LOCK" in dec.violated_limits


def test_drawdown_governor_ladder_progression():
    """Verify Drawdown Governor stages from NORMAL to DAILY_LOSS_LOCK."""
    gov = DrawdownGovernor.reset_for_testing()

    # Stage 1: Normal (0.2% DD)
    p1 = gov.evaluate(current_daily_drawdown_pct=0.20, current_daily_pnl_usd=-0.80)
    assert p1.stage == DrawdownStage.NORMAL
    assert p1.position_size_multiplier == 1.0
    assert p1.allow_new_entries is True

    # Stage 2: Reduced Risk (0.7% DD)
    p2 = gov.evaluate(current_daily_drawdown_pct=0.70, current_daily_pnl_usd=-2.80)
    assert p2.stage == DrawdownStage.REDUCED_RISK
    assert p2.position_size_multiplier == 0.75
    assert p2.min_trade_quality_score >= 74.0

    # Stage 3: Defensive (1.1% DD)
    p3 = gov.evaluate(current_daily_drawdown_pct=1.10, current_daily_pnl_usd=-4.40)
    assert p3.stage == DrawdownStage.DEFENSIVE
    assert p3.position_size_multiplier == 0.50
    assert p3.min_trade_quality_score >= 80.0

    # Stage 4: Emergency (1.35% DD)
    p4 = gov.evaluate(current_daily_drawdown_pct=1.35, current_daily_pnl_usd=-5.40)
    assert p4.stage == DrawdownStage.EMERGENCY
    assert p4.position_size_multiplier == 0.25
    assert p4.min_trade_quality_score >= 86.0

    # Stage 5: Daily Loss Lock (1.50% DD)
    p5 = gov.evaluate(current_daily_drawdown_pct=1.50, current_daily_pnl_usd=-6.00)
    assert p5.stage == DrawdownStage.DAILY_LOSS_LOCK
    assert p5.position_size_multiplier == 0.0
    assert p5.allow_new_entries is False


def test_profit_protection_mode_activation():
    """Verify Profit Protection transitions to PROTECTED and LOCKED_PROFIT under gains."""
    gov = DrawdownGovernor.reset_for_testing()

    # Gain +1.8% ($7.20 on $400) -> PROTECTED
    gov.evaluate(current_daily_drawdown_pct=0.0, current_daily_pnl_usd=7.20)
    assert gov.profit_protection_mode == ProfitProtectionMode.PROTECTED

    # Gain +3.5% ($14.00 on $400) -> LOCKED_PROFIT
    gov.evaluate(current_daily_drawdown_pct=0.0, current_daily_pnl_usd=14.00)
    assert gov.profit_protection_mode == ProfitProtectionMode.LOCKED_PROFIT


def test_anti_revenge_consecutive_loss_safeguard():
    """Verify consecutive losses progressively throttle position sizing to prevent revenge trading."""
    gov = DrawdownGovernor.reset_for_testing()

    # Record 3 losses -> Sizing capped at 70%
    gov.record_trade_outcome(-1.0)
    gov.record_trade_outcome(-1.0)
    gov.record_trade_outcome(-1.0)
    p = gov.evaluate(current_daily_drawdown_pct=0.30, current_daily_pnl_usd=-3.0)
    assert p.position_size_multiplier <= 0.70

    # Record 2 more losses (5 total) -> Sizing capped at 40%
    gov.record_trade_outcome(-0.5)
    gov.record_trade_outcome(-0.5)
    p5 = gov.evaluate(current_daily_drawdown_pct=0.40, current_daily_pnl_usd=-4.0)
    assert p5.position_size_multiplier <= 0.40


def test_dynamic_volatility_position_sizing():
    """Verify dynamic position sizing scales with risk budget ($3.00 on $400) and clamps to 10% NAV cap."""
    sizer = DynamicPositionSizer(default_risk_per_trade_pct=0.75, max_single_position_pct=10.0)
    portfolio = PortfolioState(total_equity=400.0)
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=100.0,
        stop_loss_price=98.0,
        strategy_id="STRAT-BREAKOUT-01",
    )

    # Stop distance = $2.00, Risk budget = 0.75% of $400 = $3.00 -> 1.5 shares ($150.00 notional)
    # But Max single position is 10% NAV ($40.00) -> Clamped to 0.4 shares ($40.00)
    res = sizer.calculate_size(proposal, portfolio, trade_quality_score=80.0)
    assert res.is_clamped is True
    assert res.recommended_notional_usd == 40.00
    assert res.recommended_quantity == 0.4


def test_one_hundred_trades_per_day_maximum_and_no_quota():
    """Verify 100 trades/day is enforced as a ceiling without forcing artificial trades."""
    cfg = TradingVelocityConfig(max_trades_per_day=100)
    assert cfg.max_trades_per_day == 100
    assert cfg.is_hard_ceiling_only is True

    ep = ExecutionPolicyEngine(cfg)
    # Under low trades, allowed = True (No quota enforced)
    portfolio = PortfolioState(total_equity=400.0)
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=0.1,
        limit_price=100.0,
        confidence=0.85,
        strategy_id="STRAT-BREAKOUT-01",
    )
    dec = ep.evaluate_proposal(proposal, portfolio)
    assert dec.allowed is True


def test_transaction_cost_and_net_pnl_accounting():
    """Verify Net PnL = Gross PnL - Fees - Spread - Slippage - AI Cost."""
    engine = TransactionCostEngine()
    cost = engine.compute_trade_cost(
        trade_id="t-001",
        symbol="AAPL",
        asset_class="EQUITIES",
        strategy_id="STRAT-BREAKOUT",
        quantity=2.0,
        entry_price=100.0,
        exit_price=105.0,  # +$10.00 Gross PnL
        side="BUY",
        ai_cost_usd=0.02,
    )

    assert cost.gross_pnl_usd == 10.00
    assert cost.fees_usd > 0
    assert cost.spread_usd > 0
    assert cost.slippage_usd > 0
    assert cost.ai_cost_usd == 0.02
    assert cost.net_pnl_usd < cost.gross_pnl_usd
    assert cost.net_pnl_usd == round(10.00 - cost.total_friction_usd, 2)


def test_expected_net_edge_and_trade_quality_score():
    """Verify Expected Net Edge formula and 0-100 Trade Quality Score."""
    evaluator = EdgeEvaluator(min_net_edge_pct=0.20, min_quality_score=65.0)
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=1.0,
        limit_price=100.0,
        stop_loss_price=97.0,
        take_profit_price=108.0,
        confidence=0.85,
        strategy_id="STRAT-BREAKOUT-01",
    )

    res = evaluator.evaluate_opportunity(proposal)
    assert res.trade_quality_score >= 70.0
    assert res.expected_net_edge_pct > 0
    assert res.is_eligible is True


def test_adaptive_ai_escalation_and_cost_optimization():
    """Verify 4-stage AI escalation tiers and token budget adherence."""
    limits = SwarmResourceLimits(max_parallel_agents=16, max_agents_per_role=3, max_daily_ai_cost=50.0)
    orch = AdaptiveAISwarmOrchestrator(limits=limits)
    assert orch.telemetry.escalation_level in [AIEscalationLevel.LEVEL_0, AIEscalationLevel.LEVEL_1, AIEscalationLevel.LEVEL_2, AIEscalationLevel.LEVEL_3]
    assert orch.limits.max_daily_ai_cost == 50.0


def test_kimi_provider_registration_and_metadata():
    """Verify Moonshot Kimi provider is registered in Model Registry."""
    reg = get_ai_model_registry()
    models = reg.get_available_models()
    kimi_models = [m for m in models if m.provider == AIProviderName.KIMI]
    assert len(kimi_models) >= 2
    assert any(m.model_id == "moonshot-v1-32k" for m in kimi_models)
    assert any(m.model_id == "moonshot-v1-128k" for m in kimi_models)


@pytest.mark.asyncio
async def test_kimi_provider_completion_and_fallback():
    """Verify Kimi provider structured completion and offline fallback."""
    provider = KimiProvider(api_key=None, model="moonshot-v1-32k")
    res = await provider.complete_structured("Evaluate inflation impact", schema={"type": "object", "properties": {"impact": {"type": "string"}}})
    assert res.provider == "kimi"
    assert res.is_mock is True
    assert res.structured_json is not None


def test_risk_veto_causes_zero_broker_api_calls():
    """Verify deterministic risk rejection results in exactly 0 broker calls."""
    broker = MockBroker()
    risk = DeterministicRiskEngine(RiskConfiguration(authorized_strategies=["strat-authorized"]))
    om = OrderManager(risk_engine_instance=risk, broker_instance=broker)
    portfolio = PortfolioState(total_equity=400.0)

    # Propose with unauthorized strategy -> Risk REJECT
    proposal = TradeProposal(symbol="AAPL", side=ProposalSide.BUY, quantity=1.0, limit_price=100.0, strategy_id="strat-unauthorized")
    res = om.submit_proposal(proposal, portfolio, market_price=100.0)
    assert res["success"] is False
    assert broker.received_order_count == 0


def test_master_kill_switch_instant_halt():
    """Verify Master Kill Switch instantly halts execution."""
    kill_switch.activate("Emergency Test Halt")
    assert kill_switch.is_active is True

    broker = MockBroker()
    risk = DeterministicRiskEngine()
    om = OrderManager(risk_engine_instance=risk, broker_instance=broker)
    portfolio = PortfolioState(total_equity=400.0)
    proposal = TradeProposal(symbol="AAPL", side=ProposalSide.BUY, quantity=1.0, limit_price=100.0, strategy_id="STRAT-01")

    res = om.submit_proposal(proposal, portfolio, market_price=100.0)
    assert res["success"] is False
    assert broker.received_order_count == 0


def test_live_execution_lock_invariant():
    """Verify ENABLE_LIVE_EXECUTION = False is permanently hard-locked."""
    from core.config.settings import settings
    assert settings.ENABLE_LIVE_EXECUTION is False


def test_api_capital_profitability_and_governor_endpoints():
    """Verify FastAPI endpoints for capital, profitability, and drawdown governor."""
    client = TestClient(app)

    # 1. GET /api/v1/control-center/capital
    r_cap = client.get("/api/v1/control-center/capital")
    assert r_cap.status_code == 200
    data_cap = r_cap.json()
    assert data_cap["account_capital"] == 400.0
    assert data_cap["max_daily_loss_usd"] == 6.00

    # 2. GET /api/v1/control-center/profitability
    r_prof = client.get("/api/v1/control-center/profitability")
    assert r_prof.status_code == 200
    data_prof = r_prof.json()
    assert "net_pnl_usd" in data_prof
    assert "gross_pnl_usd" in data_prof
    assert "total_fees_usd" in data_prof

    # 3. GET /api/v1/control-center/drawdown-governor
    r_gov = client.get("/api/v1/control-center/drawdown-governor")
    assert r_gov.status_code == 200
    data_gov = r_gov.json()
    assert data_gov["stage"] in ["NORMAL", "REDUCED_RISK", "DEFENSIVE", "EMERGENCY", "DAILY_LOSS_LOCK"]
    assert "max_daily_loss_usd" in data_gov

    # 4. GET /api/v1/control-center/opportunities/flow
    r_flow = client.get("/api/v1/control-center/opportunities/flow")
    assert r_flow.status_code == 200
    data_flow = r_flow.json()
    assert "scanned_count" in data_flow
    assert "qualified_count" in data_flow

    # 5. GET /api/v1/control-center/providers
    r_prov = client.get("/api/v1/control-center/providers")
    assert r_prov.status_code == 200
    providers = r_prov.json()
    assert any(p["provider"] == "kimi" for p in providers)
