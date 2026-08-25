"""Alpha Trading 305 - Tests for Capital Scaling, Fractional Kelly, HMM Regimes, Risk Parity & Broker Gateway."""

import pytest
from core.portfolio.position_sizer import (
    DynamicPositionSizer,
    SizingModelType,
    get_position_sizer,
)
from core.portfolio.dynamic_capital_allocator import (
    DynamicCapitalAllocator,
    get_capital_allocator,
)
from core.regime.regime_classifier_hmm import (
    HMMMarketState,
    get_hmm_regime_classifier,
)
from core.execution.broker_gateway import (
    BrokerType,
    ExecutionOrderStatus,
    get_broker_gateway,
)
from core.notifications.alert_service import (
    AlertType,
    get_alert_service,
)
from core.config.settings import get_settings


# 1. Parametric Capital Scaling Tests ($1k / $5k / $25k / $100k)
def test_parametric_capital_scaling_across_tiers():
    sizer = get_position_sizer()

    # Tier 1: $1,000 NAV
    t1 = sizer.set_account_capital(1000.0)
    assert t1["total_nav_usd"] == 1000.0
    assert t1["max_position_cap_usd"] == 100.0  # 10% NAV
    assert t1["max_daily_loss_lock_usd"] == 15.0  # 1.5% NAV
    assert t1["per_trade_risk_budget_usd"] == 5.0  # 0.50% NAV

    # Tier 2: $5,000 NAV
    t2 = sizer.set_account_capital(5000.0)
    assert t2["total_nav_usd"] == 5000.0
    assert t2["max_position_cap_usd"] == 500.0
    assert t2["max_daily_loss_lock_usd"] == 75.0
    assert t2["per_trade_risk_budget_usd"] == 25.0

    # Tier 3: $25,000 NAV
    t3 = sizer.set_account_capital(25000.0)
    assert t3["total_nav_usd"] == 25000.0
    assert t3["max_position_cap_usd"] == 2500.0
    assert t3["max_daily_loss_lock_usd"] == 375.0
    assert t3["per_trade_risk_budget_usd"] == 125.0

    # Tier 4: $100,000 NAV
    t4 = sizer.set_account_capital(100000.0)
    assert t4["total_nav_usd"] == 100000.0
    assert t4["max_position_cap_usd"] == 10000.0
    assert t4["max_daily_loss_lock_usd"] == 1500.0
    assert t4["per_trade_risk_budget_usd"] == 500.0

    # Reset to baseline $400 for safety tests
    sizer.set_account_capital(400.0)


# 2. Fractional Kelly Criterion Tests
def test_fractional_kelly_criterion_sizing():
    sizer = DynamicPositionSizer(base_nav=10000.0)
    # Win rate 72.4%, Reward/Risk 2.25, Quarter-Kelly (0.25)
    res = sizer.calculate_fractional_kelly_size("FOREX", "EURUSD", win_rate_pct=72.4, reward_to_risk_ratio=2.25, kelly_fraction=0.25)
    assert res.sizing_model_used == SizingModelType.FRACTIONAL_KELLY
    assert res.total_nav_usd == 10000.0
    assert res.governance_capped_size_usd <= 1000.0  # Max 10% NAV cap
    assert res.nav_percentage <= 10.0


# 3. Forex Exact Pip Position Sizing
def test_forex_exact_pip_sizing_with_lots():
    sizer = DynamicPositionSizer(base_nav=5000.0)  # $5,000 NAV -> $25 risk budget
    res = sizer.calculate_forex_pip_position_size("EURUSD", stop_loss_pips=25.0, pip_value_per_micro_lot_usd=0.10, risk_percentage_budget=0.50)
    assert res.risk_r_budget_usd == 25.0
    assert res.calculated_lots == 0.1  # 10 micro lots = 0.10 standard lots
    assert res.governance_capped_size_usd <= 500.0  # 10% NAV cap


# 4. HMM & Volatility Regime Classifier Tests
def test_hmm_regime_classification():
    classifier = get_hmm_regime_classifier()

    # Trending Expansion (ADX > 25, moderate vol)
    res_trend = classifier.classify_regime("EURUSD", "FOREX", adx_14=29.0, current_atr_pips=25.0, baseline_atr_pips=22.0)
    assert res_trend.detected_state == HMMMarketState.TRENDING_EXPANSION
    assert res_trend.defensive_scaling_multiplier == 1.0
    assert "Trend_Following" in res_trend.recommended_strategy_family

    # Ranging Compression (ADX < 20)
    res_range = classifier.classify_regime("EURUSD", "FOREX", adx_14=16.5, current_atr_pips=18.0, baseline_atr_pips=22.0)
    assert res_range.detected_state == HMMMarketState.RANGING_COMPRESSION
    assert "Mean_Reversion" in res_range.recommended_strategy_family

    # High Volatility Shock (ATR spike > 2.5x)
    res_shock = classifier.classify_regime("BTCUSD", "CRYPTO", adx_14=35.0, current_atr_pips=65.0, baseline_atr_pips=20.0)
    assert res_shock.detected_state == HMMMarketState.HIGH_VOLATILITY_SHOCK
    assert res_shock.defensive_scaling_multiplier == 0.4


# 5. Cross-Asset Risk Parity Allocator Tests
def test_cross_asset_risk_parity_allocation():
    allocator = get_capital_allocator()
    rec = allocator.generate_risk_parity_allocation(total_capital=10000.0)

    assert rec.total_capital_usd == 10000.0
    assert rec.cash_reserve_usd == 3000.0  # 30% Cash Buffer
    assert rec.portfolio_sharpe_ratio >= 2.50

    buckets = {b.bucket_id: b for b in rec.buckets}
    assert "forex_alpha" in buckets
    assert "crypto_funding_arb" in buckets
    assert "equities_compounders" in buckets
    assert "options_defined_risk" in buckets

    # Lower volatility assets receive higher risk-parity weighting
    assert buckets["crypto_funding_arb"].risk_parity_weight > buckets["equities_compounders"].risk_parity_weight


# 6. Institutional Broker Gateway Tests (MT5 / IBKR / Binance)
def test_broker_gateway_routing_and_watchdogs():
    gateway = get_broker_gateway()

    # 1. Normal Paper routing (Live lock = False)
    res_paper = gateway.route_order(
        market_id="FOREX",
        symbol="EURUSD",
        direction="LONG",
        price=1.0850,
        size_usd=40.0,
        stop_loss=1.0820,
        take_profit=1.0915,
        measured_latency_ms=25.0,
        risk_veto_passed=True,
    )
    assert res_paper.status == ExecutionOrderStatus.ROUTED_PAPER
    assert res_paper.broker_used == BrokerType.PAPER_SIMULATOR

    # 2. Risk Veto Test (ZERO broker calls)
    res_veto = gateway.route_order(
        market_id="FOREX",
        symbol="EURUSD",
        direction="LONG",
        price=1.0850,
        size_usd=40.0,
        stop_loss=1.0820,
        take_profit=1.0915,
        risk_veto_passed=False,  # Risk rejected
    )
    assert res_veto.status == ExecutionOrderStatus.REJECTED_RISK
    assert "ZERO broker calls permitted" in res_veto.rejection_reason

    # 3. Latency Watchdog (> 150ms timeout)
    res_lat = gateway.route_order(
        market_id="CRYPTO",
        symbol="BTCUSD",
        direction="LONG",
        price=65000.0,
        size_usd=40.0,
        stop_loss=64000.0,
        take_profit=67500.0,
        measured_latency_ms=210.0,  # Excessive latency
        risk_veto_passed=True,
    )
    assert res_lat.status == ExecutionOrderStatus.REJECTED_LATENCY
    assert "exceeds max timeout" in res_lat.rejection_reason


# 7. Real-Time Alert Service Tests
def test_real_time_alert_dispatcher():
    alert_service = get_alert_service()

    # Dispatch Order Opened Alert
    a1 = alert_service.dispatch_alert(
        alert_type=AlertType.ORDER_OPENED,
        market_id="FOREX",
        symbol="EURUSD",
        direction="LONG",
        price=1.0850,
        stop_loss=1.0820,
        take_profit=1.0917,
        custom_message="EURUSD LONG 0.10 lots @ 1.0850 | SL 1.0820 | TP 1.0917 (1:2.25 R:R)",
    )
    assert a1.alert_type == AlertType.ORDER_OPENED
    assert "EURUSD LONG" in a1.message

    # Dispatch Break-Even Alert
    a2 = alert_service.dispatch_alert(
        alert_type=AlertType.BREAK_EVEN_TRIGGERED,
        market_id="FOREX",
        symbol="EURUSD",
        direction="LONG",
        price=1.0880,
        custom_message="EURUSD +1.0R Reached: Stop Loss moved to Break-Even (1.0850)",
    )
    assert a2.alert_type == AlertType.BREAK_EVEN_TRIGGERED

    # Dispatch Partial Profit Alert
    a3 = alert_service.dispatch_alert(
        alert_type=AlertType.PARTIAL_PROFIT_LOCKED,
        market_id="FOREX",
        symbol="EURUSD",
        direction="LONG",
        price=1.0895,
        realized_pnl_usd=12.50,
        r_multiple=1.5,
        custom_message="EURUSD +1.5R Reached: 50% Position Closed for +$12.50 (+1.5R), Trailing 1.8x ATR Stop Active",
    )
    assert a3.alert_type == AlertType.PARTIAL_PROFIT_LOCKED
    assert a3.r_multiple == 1.5

    recent = alert_service.list_recent_alerts(limit=10)
    assert len(recent) >= 3


# 8. Zero-Cost Pure Quant Mode Tests ($0.00 Token Spend)
def test_zero_token_quant_mode():
    from ai.routing.cost_governor import get_ai_cost_governor
    settings = get_settings()
    assert getattr(settings, "ZERO_TOKEN_QUANT_MODE", True) is True

    governor = get_ai_cost_governor()
    decision = governor.evaluate_escalation(
        opportunity_id="opp-test-1",
        market_id="FOREX",
        symbol="EURUSD",
        expected_gross_edge_pct=1.20,
        position_size_usd=40.0,
        requested_tier="L4_COUNCIL",
    )
    assert decision.authorized_tier == "L0_QUANT"
    assert decision.expected_ai_cost_usd == 0.0
    assert decision.ai_cost_drag_pct == 0.0
    assert decision.escalation_approved is True
    assert "ZERO_TOKEN_QUANT_MODE Active" in decision.rejection_reason


# 9. Auto-Compounding on $400 Portfolio Tests
def test_auto_compounding_on_400_portfolio():
    sizer = get_position_sizer()
    sizer.set_account_capital(400.0)

    # Initial $400 NAV
    res1 = sizer.calculate_forex_pip_position_size("EURUSD", stop_loss_pips=20.0)
    assert res1.total_nav_usd == 400.0
    assert res1.governance_capped_size_usd <= 40.0
    assert res1.risk_r_budget_usd == 2.0  # 0.50% of $400

    # Compounding as profits accrue: NAV grows to $450.00
    comp1 = sizer.auto_compound(450.0)
    assert comp1["compounded_nav_usd"] == 450.0
    assert comp1["max_position_cap_usd"] == 45.0  # 10% of $450
    assert comp1["max_daily_loss_lock_usd"] == 6.75  # 1.5% of $450
    assert comp1["per_trade_risk_budget_usd"] == 2.25  # 0.50% of $450

    # Compounding further: NAV grows to $500.00
    comp2 = sizer.auto_compound(500.0)
    assert comp2["compounded_nav_usd"] == 500.0
    assert comp2["max_position_cap_usd"] == 50.0  # 10% of $500
    assert comp2["max_daily_loss_lock_usd"] == 7.50  # 1.5% of $500

    # Reset to baseline $400
    sizer.set_account_capital(400.0)

