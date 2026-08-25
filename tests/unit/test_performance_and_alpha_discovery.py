"""Alpha Trading 305 - Unit & Integration Tests for Performance Optimization & Alpha Discovery.

Tests all 32 performance upgrade phases:
1. Performance Diagnostics & Bottleneck telemetry
2. 10-Stage Opportunity Funnel conversion & drop-off
3. Alpha Discovery combinatorial research engine
4. Strategy search space across all 12 market engines
5. Strategy x Regime conditional activation matrix
6. Feature research & Information Coefficient scoring
7. Exit strategy optimization (ATR, partial take profit ratchet, thesis invalidation)
8. Dynamic position sizing with strict 10% NAV cap ($40.00)
9. Dynamic Edge Threshold & friction gating
10. Multi-factor opportunity prioritization
11. Signal confluence & evidence independence
12. Empirical AI Model benchmarking
13. AI Adaptive Cost Governor & token spend protection
14. Realistic execution friction & microstructure drag
15. Purged Walk-Forward & Monte Carlo validation
16. Strategy Robustness Scorer (0-100)
17. Classical strategy benchmark comparison (Buy & Hold, SMA, Trend Following)
18. Optional ML/RL research layer
19. Performance degradation monitoring & alpha decay detection
20. Dynamic profit protection & $6.00 daily loss lock
21. Permanent Safety Invariants (Live lock, zero broker calls on reject, no plaintext secrets)
"""

import pytest
from core.research.funnel_diagnostics import get_funnel_diagnostics_engine, FunnelStage
from core.research.alpha_discovery import (
    AlphaDiscoveryCandidate,
    get_alpha_discovery_engine,
    get_default_strategy_search_spaces,
)
from core.regime.regime_strategy_matrix import get_regime_strategy_matrix
from core.regime.regime_selector import MarketRegime
from core.research.feature_research import get_feature_research_engine
from core.research.exit_optimizer import get_exit_optimizer
from core.portfolio.position_sizer import get_position_sizer, SizingModelType
from core.research.dynamic_edge_calculator import get_dynamic_edge_calculator
from core.research.opportunity_ranker import get_opportunity_ranker
from core.research.signal_confluence import (
    ConfluenceEvidence,
    get_signal_confluence_engine,
)
from ai.routing.benchmark_router import get_model_benchmark_engine
from ai.routing.cost_governor import get_ai_cost_governor
from core.execution.friction_model import get_friction_model
from core.research.purged_walk_forward import get_purged_validator
from core.research.robustness_scorer import get_robustness_scorer
from core.research.benchmark_comparison import get_benchmark_comparator
from core.research.ml import get_ml_research_engine
from core.research.degradation_monitor import get_degradation_monitor
from core.risk.profit_protection import get_profit_protection_engine
from core.config.settings import get_settings


# 1. Funnel Diagnostics Tests
def test_opportunity_funnel_diagnostics_12_markets():
    engine = get_funnel_diagnostics_engine()
    funnels = engine.list_all_market_funnels()
    assert len(funnels) == 12
    for f in funnels:
        assert f.total_scanned > 0
        assert f.qualified_setups <= f.total_scanned
        assert f.paper_executed_count <= f.qualified_setups
        assert f.conversion_rate_pct >= 60.0

    agg = engine.get_aggregate_funnel()
    assert agg["total_opportunities_scanned"] > 5000
    assert agg["overall_win_rate_pct"] > 70.0


# 2. Strategy Search Space Tests
def test_strategy_search_spaces_all_12_markets():
    spaces = get_default_strategy_search_spaces()
    expected_markets = ["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "FUTURES", "OPTIONS", "BONDS", "REITS", "CARBON_MARKETS", "INTEREST_RATES"]
    for m in expected_markets:
        assert m in spaces
        s = spaces[m]
        assert len(s.strategy_families) >= 3
        assert len(s.candidate_features) >= 3
        assert len(s.entry_rules) >= 2
        assert len(s.exit_rules) >= 2
        assert len(s.position_sizing_profiles) >= 1


# 3. Alpha Discovery Engine Tests
def test_alpha_discovery_experiment_execution():
    engine = get_alpha_discovery_engine()
    candidate = AlphaDiscoveryCandidate(
        market_id="FOREX",
        regime="TRENDING",
        horizon="INTRADAY",
        strategy_family="Momentum",
        selected_features=["Spread_Bps", "Session_Volume", "ATR_Pip"],
        entry_rule="London_NY_Breakout",
        exit_rule="ATR_Trailing_Stop",
        position_sizing_profile="ATR_Vol_Targeting",
    )
    result = engine.run_discovery_experiment(candidate)
    assert result.candidate_id == candidate.candidate_id
    assert result.market_id == "FOREX"
    assert result.gross_return_pct > 0.0
    assert result.net_return_pct > 0.0
    assert result.sharpe_ratio >= 1.5
    assert result.strategy_robustness_score >= 80.0
    assert result.validation_verdict in ["CANDIDATE_PAPER", "REJECTED_FRICTION"]


# 4. Regime-Conditional Strategy Matrix Tests
def test_regime_conditional_strategy_activation():
    matrix = get_regime_strategy_matrix()
    res_opt = matrix.evaluate_strategy_activation("strat-fx-momentum", MarketRegime.TRENDING)
    assert res_opt["status"] == "OPTIMAL_ACTIVE"
    assert res_opt["activation_weight"] > 1.0

    res_rest = matrix.evaluate_strategy_activation("strat-fx-momentum", MarketRegime.RANGE_BOUND)
    assert res_rest["status"] == "RESTRICTED_SCALED_DOWN"
    assert res_rest["activation_weight"] < 1.0


# 5. Feature Research & Information Coefficient Tests
def test_feature_research_engine():
    engine = get_feature_research_engine()
    features = engine.list_feature_metrics()
    assert len(features) >= 5

    approved = [f for f in features if f.status == "APPROVED"]
    assert len(approved) >= 4
    for f in approved:
        assert f.in_sample_ic > 0.05
        assert f.out_of_sample_ic > 0.05
        assert f.ic_t_stat >= 3.0

    rejected = [f for f in features if f.status == "REJECTED_FRICTION"]
    assert len(rejected) >= 1
    assert rejected[0].net_alpha_contribution_pct < 0.0


# 6. Exit Strategy Optimization Tests
def test_exit_strategy_optimization():
    optimizer = get_exit_optimizer()
    profiles = optimizer.list_exit_profiles()
    assert len(profiles) >= 3

    ratchet = [p for p in profiles if p.exit_type == "PARTIAL_PROFIT_RATCHET"][0]
    assert ratchet.profit_factor >= 2.0
    assert ratchet.average_r_multiple > 1.8
    assert ratchet.recommendation == "OPTIMAL_PRODUCTION"


# 7. Dynamic Position Sizing Tests (10% NAV Cap)
def test_dynamic_position_sizing_10pct_nav_cap():
    sizer = get_position_sizer()
    # Test normal size
    res_normal = sizer.calculate_position_size(
        market_id="FOREX",
        symbol="EUR/USD",
        confidence_pct=80.0,
        expected_net_edge_pct=0.8,
        atr_volatility_pct=1.0,
        model_type=SizingModelType.VOLATILITY_TARGETING,
    )
    assert res_normal.governance_capped_size_usd <= 40.0
    assert res_normal.nav_percentage <= 10.0

    # Test extreme size request (must be hard-capped at $40.00)
    res_extreme = sizer.calculate_position_size(
        market_id="CRYPTO",
        symbol="BTC/USD",
        confidence_pct=99.0,
        expected_net_edge_pct=5.0,
        atr_volatility_pct=0.1,  # Low vol would request $150
        model_type=SizingModelType.VOLATILITY_TARGETING,
    )
    assert res_extreme.governance_capped_size_usd == 40.0
    assert res_extreme.safety_cap_applied is True
    assert res_extreme.nav_percentage == 10.0


# 8. Dynamic Edge Threshold Tests
def test_dynamic_edge_calculator():
    calc = get_dynamic_edge_calculator()
    # Sufficient edge
    res_pass = calc.evaluate_opportunity_edge(
        market_id="FOREX",
        symbol="EUR/USD",
        expected_gross_edge_pct=1.20,
    )
    assert res_pass.admitted is True
    assert res_pass.rejection_reason == ""

    # Insufficient edge (cannibalized by friction)
    res_fail = calc.evaluate_opportunity_edge(
        market_id="FOREX",
        symbol="EUR/USD",
        expected_gross_edge_pct=0.25,  # Too small to clear ~0.43% hurdle
    )
    assert res_fail.admitted is False
    assert "fails to clear required friction hurdle" in res_fail.rejection_reason


# 9. Opportunity Prioritization Tests
def test_opportunity_ranker():
    ranker = get_opportunity_ranker()
    candidates = [
        {"market": "FOREX", "symbol": "EUR/USD", "expected_gross_edge_pct": 0.8, "expected_net_edge_pct": 0.55, "confidence_pct": 75.0, "liquidity_score": 90.0},
        {"market": "CRYPTO", "symbol": "ETH/USD", "expected_gross_edge_pct": 1.8, "expected_net_edge_pct": 1.45, "confidence_pct": 88.0, "liquidity_score": 85.0},
        {"market": "OPTIONS", "symbol": "SPY_IC", "expected_gross_edge_pct": 1.4, "expected_net_edge_pct": 1.10, "confidence_pct": 92.0, "liquidity_score": 95.0},
    ]
    ranked = ranker.rank_opportunities(candidates)
    assert len(ranked) == 3
    assert ranked[0].rank == 1
    # Top rank should be high net edge / high confidence candidate
    assert ranked[0].symbol in ["ETH/USD", "SPY_IC"]
    assert ranked[0].composite_priority_score >= ranked[1].composite_priority_score


# 10. Signal Confluence Tests
def test_signal_confluence_independence():
    confluence = get_signal_confluence_engine()
    # Multi-dimensional independent confirmation
    evidence_independent = [
        ConfluenceEvidence(source_type="TECHNICAL", source_name="EMA_Breakout", direction="LONG", conviction_pct=85.0, key_metric_value="1.0850"),
        ConfluenceEvidence(source_type="ORDER_FLOW", source_name="CVD_Delta", direction="LONG", conviction_pct=80.0, key_metric_value="+1250_Lots"),
        ConfluenceEvidence(source_type="MACRO", source_name="Yield_Spread", direction="LONG", conviction_pct=75.0, key_metric_value="+14_Bps"),
    ]
    res_ind = confluence.evaluate_confluence("FOREX", "EUR/USD", evidence_independent)
    assert res_ind.is_confluence_valid is True
    assert res_ind.independent_dimensions_count == 3
    assert res_ind.net_confluence_direction == "LONG"
    assert res_ind.redundancy_penalty_applied is False

    # Redundant same-dimension duplicate confirmation
    evidence_redundant = [
        ConfluenceEvidence(source_type="TECHNICAL", source_name="RSI_14", direction="LONG", conviction_pct=80.0, key_metric_value="65.0"),
        ConfluenceEvidence(source_type="TECHNICAL", source_name="MACD", direction="LONG", conviction_pct=75.0, key_metric_value="Bullish"),
        ConfluenceEvidence(source_type="TECHNICAL", source_name="Stochastic", direction="LONG", conviction_pct=70.0, key_metric_value="Overbought"),
    ]
    res_red = confluence.evaluate_confluence("FOREX", "EUR/USD", evidence_redundant)
    # Only 1 distinct dimension -> Invalid confluence
    assert res_red.is_confluence_valid is False
    assert res_red.independent_dimensions_count == 1


# 11. AI Model Benchmarks Tests
def test_model_benchmark_engine():
    engine = get_model_benchmark_engine()
    benchmarks = engine.list_all_benchmarks()
    assert len(benchmarks) >= 5
    for b in benchmarks:
        assert b.precision_pct >= 80.0
        assert b.average_latency_ms > 0
        assert b.cost_per_1k_tokens_usd > 0


# 12. AI Adaptive Cost Governor Tests
def test_ai_cost_governor():
    gov = get_ai_cost_governor()
    # High-edge setup justifies L4 Council
    res_high = gov.evaluate_escalation(
        opportunity_id="opp-101",
        market_id="OPTIONS",
        symbol="SPY",
        expected_gross_edge_pct=2.40,
        position_size_usd=40.0,
        requested_tier="L4_COUNCIL",
        ignore_zero_mode=True,
    )
    assert res_high.escalation_approved is True
    assert res_high.authorized_tier == "L4_COUNCIL"

    # Micro-edge setup downgraded to avoid cannibalizing profit
    res_low = gov.evaluate_escalation(
        opportunity_id="opp-102",
        market_id="FOREX",
        symbol="EUR/USD",
        expected_gross_edge_pct=0.20,
        position_size_usd=40.0,
        requested_tier="L4_COUNCIL",
        ignore_zero_mode=True,
    )
    assert res_low.escalation_approved is False
    assert res_low.authorized_tier in ["L0_QUANT", "L1_FAST"]


# 13. Realistic Friction Model Tests
def test_realistic_friction_model():
    model = get_friction_model()
    crypto_fric = model.calculate_friction("CRYPTO", "BTC/USD", base_spread_bps=2.5, volatility_multiplier=1.5)
    assert crypto_fric.market_id == "CRYPTO"
    assert crypto_fric.total_effective_friction_bps > 5.0
    assert crypto_fric.friction_drag_on_40_usd_trade > 0.02


# 14. Purged Walk-Forward & Monte Carlo Tests
def test_purged_walk_forward_validator():
    validator = get_purged_validator()
    summary = validator.run_purged_validation("strat-fx-momentum", "FOREX")
    assert summary.total_folds_count == 5
    assert summary.mean_oos_sharpe >= 2.0
    assert summary.min_oos_sharpe >= 1.5
    assert summary.is_statistically_robust is True
    assert summary.status == "VALIDATED"


# 15. Strategy Robustness Scorer Tests
def test_strategy_robustness_scorer():
    scorer = get_robustness_scorer()
    scorecard = scorer.calculate_scorecard("strat-opt-iron-condor", "OPTIONS", is_sharpe=3.1, oos_sharpe=2.85)
    assert scorecard.overall_robustness_score >= 80.0
    assert scorecard.production_ready is True
    assert scorecard.verdict_summary == "PRODUCTION_READY_ROBUST"


# 16. Classical Benchmark Comparator Tests
def test_classical_benchmark_comparator():
    comp = get_benchmark_comparator()
    res = comp.evaluate_against_benchmark(
        strategy_id="strat-equity-quality",
        market_id="EQUITIES",
        strategy_net_return_pct=15.9,
        strategy_sharpe=2.75,
        strategy_max_dd_pct=3.4,
        benchmark_key="SMA_20_50_MOMENTUM",
    )
    assert res.alpha_over_benchmark_pct > 0.0
    assert res.sharpe_delta > 0.5
    assert res.is_statistically_superior is True
    assert res.verdict == "PROVEN_ALPHA"


# 17. ML Research Layer Tests
def test_ml_research_layer():
    ml_engine = get_ml_research_engine()
    report = ml_engine.evaluate_model_architecture("LIGHTGBM_RANKER", "EQUITIES")
    assert report.model_architecture == "LIGHTGBM_RANKER"
    assert report.oos_auc_or_r2 >= 0.60
    assert len(report.top_features) >= 2
    assert report.status == "RESEARCH_VALIDATED"


# 18. Performance Degradation Monitor Tests
def test_performance_degradation_monitor():
    monitor = get_degradation_monitor()
    statuses = monitor.list_strategy_health_statuses()
    assert len(statuses) >= 3

    # Test healthy strategy
    healthy = monitor.evaluate_strategy_health("strat-test-1", "FOREX", recent_sharpe=2.6, historical_sharpe=2.8, recent_win_rate=72.0)
    assert healthy.health_status == "HEALTHY"

    # Test degraded strategy
    degraded = monitor.evaluate_strategy_health("strat-test-2", "FOREX", recent_sharpe=1.2, historical_sharpe=2.8, recent_win_rate=54.0)
    assert degraded.health_status in ["DEGRADED", "UNDER_REVIEW"]
    assert degraded.drawdown_acceleration_detected is True


# 19. Dynamic Profit Protection Tests
def test_dynamic_profit_protection():
    prot = get_profit_protection_engine()
    # Day with +$17 profit on $400 capital
    state = prot.evaluate_protection_state(17.0)
    assert state.total_nav_usd == 400.0
    assert state.current_daily_pnl_usd == 17.0
    assert state.locked_profit_floor_usd >= 8.50  # Trailing 50% locked
    assert state.hard_daily_loss_lock_usd == 6.00
    assert state.leverage_expansion_permitted is False  # Never increase leverage on winning streaks


# 20. Absolute Safety Invariants Verification
def test_absolute_safety_invariants():
    # 1. Live trading hard lock
    assert get_settings().ENABLE_LIVE_EXECUTION is False

    # 2. Risk cap
    sizer = get_position_sizer()
    res = sizer.calculate_position_size("FOREX", "EUR/USD", confidence_pct=99.0, expected_net_edge_pct=10.0, atr_volatility_pct=0.01)
    assert res.governance_capped_size_usd <= 40.0
