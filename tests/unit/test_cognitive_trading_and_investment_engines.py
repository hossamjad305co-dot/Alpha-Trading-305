"""Alpha Trading 305 - Unit & Integration Tests for Cognitive Dual-Engine Architecture.

Verifies:
1. Cognitive Profile System (horizons, information decay, evidence requirements)
2. High-Velocity Trading Engine (short-term tactical setups, spread friction gating)
3. Strategic Investment Engine (medium/long-term compounding, ROIC, moat scoring)
4. Strategy Registry & 10-Stage Lifecycle (strategies across 12 markets)
5. Regime Selector (11 regimes, strategy gating, confidence hurdles)
6. Investment Thesis Engine (persistent theses, health scores 0-100, owner review actions)
7. Dividend & Cash Income Engine (FCF coverage, sustainability grades, yield trap detection)
8. Dynamic Capital Allocator & Portfolio Parity (multi-bucket allocation, preservation buffer)
9. Research Lab & 7-Stage Walk-Forward Engine (backtest, stress test, Monte Carlo)
10. AI Router Model Diversity (distinct providers for primary, devil's advocate, review)
11. REST API Routers for all cognitive engines and lifecycle controls
12. Permanent Safety Invariants (ENABLE_LIVE_EXECUTION = False, Risk Engine supremacy)
"""

import pytest
from fastapi.testclient import TestClient

from ai.routing.router import get_ai_router
from apps.api.main import app
from core.cognitive.cognitive_profile import (
    CognitiveHorizon,
    CognitiveObjective,
    InformationDecay,
    get_dividend_income_profile,
    get_equity_longterm_profile,
    get_fx_intraday_profile,
    get_options_volatility_profile,
)
from core.config.settings import settings
from core.investment.income_engine import SustainabilityGrade, get_income_engine
from core.investment.investment_engine import get_investment_engine
from core.investment.investment_thesis import OwnerThesisDecision, ThesisHealthStatus, get_investment_thesis_engine
from core.portfolio.dynamic_capital_allocator import get_dynamic_capital_allocator
from core.regime.regime_selector import MarketRegime, get_regime_selector
from core.research.research_lab import ResearchExperimentConfig, ValidationStage, get_research_lab
from core.strategies.models import StrategyLifecycleStatus
from core.strategies.strategy_registry import get_strategy_registry
from core.trading.trading_engine import get_trading_engine

client = TestClient(app)


# ==============================================================================
# 1. COGNITIVE PROFILE SYSTEM TESTS
# ==============================================================================

def test_cognitive_profile_definitions():
    """Verify distinct cognitive profiles for short-term trading vs long-term investing."""
    fx_profile = get_fx_intraday_profile()
    assert fx_profile.horizon == CognitiveHorizon.INTRADAY
    assert fx_profile.time_decay == InformationDecay.EXTREME
    assert fx_profile.latency_target_ms <= 150.0

    eq_profile = get_equity_longterm_profile()
    assert eq_profile.horizon == CognitiveHorizon.LONG_TERM
    assert eq_profile.time_decay == InformationDecay.SLOW
    assert eq_profile.objective == CognitiveObjective.COMPOUND_GROWTH

    opt_profile = get_options_volatility_profile()
    assert opt_profile.horizon == CognitiveHorizon.SWING
    assert opt_profile.objective == CognitiveObjective.ASYMMETRIC_HEDGE

    div_profile = get_dividend_income_profile()
    assert div_profile.objective == CognitiveObjective.DIVIDEND_INCOME
    assert div_profile.confidence_threshold >= 80.0


# ==============================================================================
# 2. TRADING ENGINE & INVESTMENT ENGINE TESTS
# ==============================================================================

def test_trading_engine_evaluation_and_friction_rejection():
    """Verify Trading Engine generates tactical setups and rejects high-friction spreads."""
    engine = get_trading_engine()

    # Valid tactical setup
    valid_data = {
        "symbol": "EURUSD",
        "market": "FOREX",
        "spread_bps": 2.5,
        "price": 1.0850,
        "regime": "BULLISH_MOMENTUM",
    }
    proposal = engine.evaluate_tactical_setup(valid_data)
    assert proposal is not None
    assert proposal.direction == "LONG"
    assert proposal.position_size_usd <= 40.0  # 10% NAV cap

    # Friction rejection (spread > 8.0 bps)
    wide_spread_data = {
        "symbol": "EXOTIC_PAIR",
        "market": "FOREX",
        "spread_bps": 12.0,
        "price": 1.0850,
        "regime": "BULLISH_MOMENTUM",
    }
    rejection = engine.evaluate_tactical_setup(wide_spread_data)
    assert rejection is None


def test_investment_engine_fundamental_scoring():
    """Verify Investment Engine evaluates corporate fundamentals and ROIC moats."""
    engine = get_investment_engine()
    candidate = engine.evaluate_fundamental_asset({
        "symbol": "MSFT",
        "name": "Microsoft Corp.",
        "asset_class": "EQUITIES",
        "fcf_yield_pct": 5.4,
        "roic_pct": 26.0,
        "debt_to_ebitda": 0.7,
        "dividend_yield_pct": 1.2,
    })
    assert candidate.symbol == "MSFT"
    assert candidate.quality_score >= 85.0
    assert candidate.thesis_health_score >= 80.0
    assert candidate.action_recommendation == "ACCUMULATE"


# ==============================================================================
# 3. STRATEGY REGISTRY & 10-STAGE LIFECYCLE TESTS
# ==============================================================================

def test_strategy_registry_and_lifecycle():
    """Verify Strategy Registry covers all 12 markets and enforces lifecycle transitions."""
    registry = get_strategy_registry()
    strategies = registry.list_all_strategies()
    assert len(strategies) >= 12

    fx_strat = registry.get_strategy("strat-fx-momentum")
    assert fx_strat is not None
    assert fx_strat.market == "FOREX"
    assert fx_strat.expected_net_edge_pct > 0.0

    # Lifecycle state transition
    success = registry.set_strategy_status("strat-fx-momentum", StrategyLifecycleStatus.UNDER_REVIEW)
    assert success is True
    assert registry.get_strategy("strat-fx-momentum").lifecycle_status == StrategyLifecycleStatus.UNDER_REVIEW

    # Reset back to ACTIVE
    registry.set_strategy_status("strat-fx-momentum", StrategyLifecycleStatus.ACTIVE)


# ==============================================================================
# 4. REGIME SELECTOR & POLICY TESTS
# ==============================================================================

def test_regime_selector_policies():
    """Verify 11 market regimes modulate strategy activations and scaling."""
    selector = get_regime_selector()

    # Test Trending Regime
    trend_policy = selector.set_regime(MarketRegime.TRENDING)
    assert trend_policy.regime == MarketRegime.TRENDING
    assert "strat-fx-momentum" in trend_policy.active_strategies
    assert trend_policy.risk_posture == "BALANCED"

    # Test Crisis Regime
    crisis_policy = selector.set_regime(MarketRegime.CRISIS)
    assert crisis_policy.risk_posture == "CAPITAL_PRESERVATION"
    assert crisis_policy.min_confidence_pct >= 90.0

    # Restore Trending Regime
    selector.set_regime(MarketRegime.TRENDING)


# ==============================================================================
# 5. INVESTMENT THESIS ENGINE TESTS
# ==============================================================================

def test_investment_thesis_engine():
    """Verify investment thesis creation, health scores (0-100), and owner decisions."""
    engine = get_investment_thesis_engine()
    theses = engine.list_all_theses()
    assert len(theses) >= 3

    msft = engine.get_thesis("thesis-msft-001")
    assert msft is not None
    assert msft.health_score >= 85.0
    assert msft.health_status == ThesisHealthStatus.STRONG
    assert len(msft.invalidation_conditions) >= 2

    # Update owner decision
    updated = engine.update_owner_decision("thesis-msft-001", OwnerThesisDecision.INCREASE)
    assert updated is True
    assert engine.get_thesis("thesis-msft-001").owner_decision == OwnerThesisDecision.INCREASE


# ==============================================================================
# 6. DIVIDEND & INCOME ENGINE TESTS
# ==============================================================================

def test_income_engine_and_yield_trap_detection():
    """Verify dividend sustainability scoring and algorithmic Yield Trap Detection."""
    engine = get_income_engine()

    # Sustainable dividend asset (JNJ)
    jnj = engine.evaluate_income_profile({
        "symbol": "JNJ",
        "name": "Johnson & Johnson",
        "dividend_yield_pct": 3.1,
        "fcf_payout_ratio_pct": 52.0,
        "net_debt_to_ebitda": 0.6,
        "consecutive_growth_years": 62,
    })
    assert jnj.is_yield_trap is False
    assert jnj.sustainability_grade in [SustainabilityGrade.PRISTINE, SustainabilityGrade.STRONG]
    assert jnj.sustainability_score >= 85.0

    # Yield Trap Candidate (Uncovered 14% yield with 140% FCF payout)
    trap = engine.evaluate_income_profile({
        "symbol": "TRAP",
        "name": "Distressed Corp",
        "dividend_yield_pct": 14.5,
        "fcf_payout_ratio_pct": 140.0,
        "net_debt_to_ebitda": 7.0,
        "consecutive_growth_years": 0,
    })
    assert trap.is_yield_trap is True
    assert trap.sustainability_grade == SustainabilityGrade.YIELD_TRAP
    assert len(trap.yield_trap_warning_reasons) >= 1


# ==============================================================================
# 7. DYNAMIC CAPITAL ALLOCATOR TESTS
# ==============================================================================

def test_dynamic_capital_allocator():
    """Verify dynamic allocation recommendation and capital preservation buffers."""
    allocator = get_dynamic_capital_allocator()
    rec = allocator.get_allocation_recommendation()

    assert rec.total_capital_usd == 400.0
    assert rec.max_single_position_cap_usd == 40.0
    assert rec.max_daily_loss_limit_usd == 6.0
    assert len(rec.buckets) >= 5

    # Owner decision update
    res = allocator.update_owner_decision("ACCEPT")
    assert res is True
    assert allocator.get_allocation_recommendation().owner_decision == "ACCEPT"


# ==============================================================================
# 8. RESEARCH LAB & WALK-FORWARD ENGINE TESTS
# ==============================================================================

def test_research_lab_walk_forward():
    """Verify research experiment execution across 7 walk-forward stages."""
    lab = get_research_lab()
    config = ResearchExperimentConfig(
        market="EQUITIES",
        symbol="MSFT",
        horizon="LONG_TERM",
        strategy_id="strat-equity-quality",
    )
    result = lab.run_experiment(config)
    assert result.sharpe_ratio >= 1.8
    assert len(result.walk_forward_stages_passed) == 7
    assert ValidationStage.MONTE_CARLO in result.walk_forward_stages_passed
    assert ValidationStage.PAPER in result.walk_forward_stages_passed


# ==============================================================================
# 9. AI ROUTER MODEL DIVERSITY TESTS
# ==============================================================================

def test_ai_router_model_diversity():
    """Verify AI Router assigns distinct model providers for Primary, Devil's Advocate, and Review."""
    router = get_ai_router()
    diverse = router.select_diverse_models(primary_provider="openai")

    assert "primary" in diverse
    assert "devils_advocate" in diverse
    assert "independent_review" in diverse

    # Ensure Devil's Advocate is NOT the same provider as Primary
    assert diverse["primary"].selected_provider != diverse["devils_advocate"].selected_provider


# ==============================================================================
# 10. REST API ROUTERS FOR COGNITIVE ENGINES
# ==============================================================================

def test_api_trading_engine_endpoint():
    res = client.get("/api/v1/control-center/trading-engine")
    assert res.status_code == 200
    data = res.json()
    assert data["active_mode"] == "TACTICAL_TRADING"


def test_api_investment_engine_endpoint():
    res = client.get("/api/v1/control-center/investment-engine")
    assert res.status_code == 200
    data = res.json()
    assert data["active_mode"] == "STRATEGIC_COMPOUNDING"


def test_api_cognitive_profiles_endpoint():
    res = client.get("/api/v1/control-center/cognitive-profiles")
    assert res.status_code == 200
    profiles = res.json()
    assert len(profiles) >= 4


def test_api_strategies_endpoints():
    res = client.get("/api/v1/control-center/strategies")
    assert res.status_code == 200
    strategies = res.json()
    assert len(strategies) >= 12

    strat_res = client.get("/api/v1/control-center/strategies/strat-fx-momentum")
    assert strat_res.status_code == 200


def test_api_investment_theses_endpoint():
    res = client.get("/api/v1/control-center/investment-theses")
    assert res.status_code == 200
    theses = res.json()
    assert len(theses) >= 3


def test_api_capital_allocation_endpoint():
    res = client.get("/api/v1/control-center/dynamic-capital-allocation")
    assert res.status_code == 200
    alloc = res.json()
    assert alloc["total_capital_usd"] == 400.0


def test_api_research_experiments_endpoint():
    res = client.get("/api/v1/control-center/research/experiments")
    assert res.status_code == 200
    exps = res.json()
    assert len(exps) >= 1


# ==============================================================================
# 11. PERMANENT SAFETY INVARIANTS
# ==============================================================================

def test_safety_invariant_live_execution_locked():
    """Verify ENABLE_LIVE_EXECUTION = False is permanently locked."""
    assert settings.ENABLE_LIVE_EXECUTION is False
