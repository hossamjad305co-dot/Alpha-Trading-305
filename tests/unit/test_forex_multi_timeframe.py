"""Alpha Trading 305 - Unit Tests for Forex Multi-Timeframe Alignment & Dynamic Sizing."""

import pytest
from core.markets.forex_engine.forex_multi_timeframe import (
    ForexMultiTimeframeEngine,
    ForexSession,
    TimeframeTrend,
    get_forex_multi_timeframe_engine,
)
from core.markets.forex_engine.forex_engine import ForexMarketEngine
from core.portfolio.position_sizer import get_position_sizer


def test_forex_multi_timeframe_bullish_alignment():
    mtf = get_forex_multi_timeframe_engine()
    res = mtf.evaluate_alignment(
        symbol="EURUSD",
        h4_trend=TimeframeTrend.BULLISH,
        h1_trend=TimeframeTrend.BULLISH,
        m15_setup="FVG_PULLBACK",
        m5_trigger="MICRO_BOS_CONFIRMED",
        session=ForexSession.LONDON_NY_OVERLAP,
        current_spread_bps=1.5,
    )
    assert res.is_timeframe_aligned is True
    assert res.recommended_direction == "LONG"
    assert res.alignment_conviction_pct >= 80.0
    assert res.rejection_reason == ""


def test_forex_multi_timeframe_bearish_alignment():
    mtf = get_forex_multi_timeframe_engine()
    res = mtf.evaluate_alignment(
        symbol="GBPUSD",
        h4_trend=TimeframeTrend.BEARISH,
        h1_trend=TimeframeTrend.BEARISH,
        m15_setup="LIQUIDITY_SWEEP",
        m5_trigger="MICRO_BOS_CONFIRMED",
        session=ForexSession.LONDON,
        current_spread_bps=1.8,
    )
    assert res.is_timeframe_aligned is True
    assert res.recommended_direction == "SHORT"
    assert res.rejection_reason == ""


def test_forex_spread_and_rollover_gating():
    mtf = get_forex_multi_timeframe_engine()
    # 1. Rollover window
    res_roll = mtf.evaluate_alignment(
        symbol="EURUSD",
        h4_trend=TimeframeTrend.BULLISH,
        h1_trend=TimeframeTrend.BULLISH,
        m15_setup="FVG_PULLBACK",
        m5_trigger="MICRO_BOS_CONFIRMED",
        session=ForexSession.ROLLOVER_RESTRICTED,
    )
    assert res_roll.is_timeframe_aligned is False
    assert "rollover" in res_roll.rejection_reason

    # 2. Spread spike
    res_spread = mtf.evaluate_alignment(
        symbol="EURUSD",
        h4_trend=TimeframeTrend.BULLISH,
        h1_trend=TimeframeTrend.BULLISH,
        m15_setup="FVG_PULLBACK",
        m5_trigger="MICRO_BOS_CONFIRMED",
        session=ForexSession.LONDON,
        current_spread_bps=3.8,  # > 2.5 bps cutoff
    )
    assert res_spread.is_timeframe_aligned is False
    assert "exceeds max gating cutoff" in res_spread.rejection_reason


def test_forex_pip_position_sizing_exact_calculation():
    sizer = get_position_sizer()
    res = sizer.calculate_forex_pip_position_size(
        symbol="EURUSD",
        stop_loss_pips=20.0,
        pip_value_per_micro_lot_usd=0.10,
        risk_percentage_budget=0.50,  # 0.50% on $400 = $2.00
    )
    assert res.risk_r_budget_usd == 2.00
    assert res.governance_capped_size_usd <= 40.0
    assert res.nav_percentage <= 10.0


def test_forex_engine_full_lifecycle_with_smart_exits():
    engine = ForexMarketEngine()
    ingested = engine.ingest_data({
        "symbol": "EURUSD",
        "price": 1.0850,
        "spread_bps": 1.5,
        "session": "LONDON_NY_OVERLAP",
        "h4_trend": "BULLISH",
        "h1_trend": "BULLISH",
        "m15_setup": "FVG_PULLBACK",
        "m5_trigger": "MICRO_BOS_CONFIRMED",
    })
    assert engine.validate_data(ingested) is True

    opps = engine.scan_opportunities(ingested)
    assert len(opps) == 1
    opp = opps[0]
    assert opp["direction"] == "LONG"
    assert opp["expected_r_multiple"] == 2.25
    assert opp["break_even_trigger_r"] == 1.0
    assert opp["partial_take_profit_r"] == 1.5
    assert opp["trailing_stop_atr_multiplier"] == 1.8

    signals = engine.dispatch_agents(opp)
    assert len(signals) == 10

    consensus = engine.evaluate_consensus(signals)
    assert consensus["is_consensus"] is True
    assert consensus["consensus_direction"] == "LONG"

    edge = engine.calculate_expected_edge(signals, friction_bps=1.5)
    assert edge["expected_net_edge_pct"] > 0.8

    risk_eval = engine.calculate_market_risk(opp)
    assert risk_eval["risk_passed"] is True

    decision = engine.produce_market_decision(consensus, risk_eval)

    proposal = engine.create_paper_proposal(decision, opp)
    assert proposal is not None
    assert proposal.symbol == "EURUSD"
    assert proposal.direction == "LONG"
    assert proposal.expected_risk_reward == 2.25
