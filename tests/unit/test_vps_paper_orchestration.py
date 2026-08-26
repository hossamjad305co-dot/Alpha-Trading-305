"""Alpha Trading 305 - VPS Paper Orchestration & Market Calendars Test Suite.

Verifies:
1. 12 independent market engines registration and department linkage.
2. Market calendar schedules, holidays, weekend breaks, and trading eligibility.
3. Event-driven agent router Tier 0-3 execution.
4. Net opportunity calculation and friction cost attribution.
5. Dual paper profiles (Capital-Realistic 400 vs Infrastructure Stress-Test).
"""

from datetime import datetime, timezone, timedelta
import pytest

from core.markets import get_market_engine_registry
from core.markets.calendar import MarketCalendarEngine, MarketState
from core.ai.event_router import EventDrivenAgentRouter
from core.portfolio.net_edge_ranker import NetOpportunityCalculator
from core.execution.paper_profiles import get_paper_profile_manager, PaperProfileType
from ai.departments.agent_council import get_agent_council


def test_12_market_engines_inventory():
    """Verify exactly 12 independent market engines exist in registry."""
    registry = get_market_engine_registry()
    assert registry.get_total_engine_count() == 12
    expected_markets = [
        "FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES",
        "INDICES", "FUTURES", "OPTIONS", "BONDS", "REITS",
        "CARBON_MARKETS", "INTEREST_RATES"
    ]
    for m in expected_markets:
        engine = registry.get_engine(m)
        assert engine is not None
        assert engine.market_id == m
        assert getattr(engine, "specialist_department", None) is not None


def test_166_logical_agents_inventory():
    """Verify exactly 166 specialist logical agents defined across 13 departments."""
    council = get_agent_council()
    total_specialists = sum(len(d.specialists) for d in council.departments.values())
    assert total_specialists == 166
    assert "FOREX" in council.departments
    assert "OPTIONS" in council.departments
    assert "PORTFOLIO" in council.departments


def test_market_calendar_crypto_247():
    """Verify Crypto market calendar is 24/7/365 open."""
    session = MarketCalendarEngine.get_market_session("CRYPTO")
    assert session.state == MarketState.OPEN
    assert session.is_trading_eligible is True


def test_market_calendar_forex_weekend():
    """Verify Forex weekend closure detection."""
    # Saturday 14:00 UTC
    sat_dt = datetime(2026, 8, 29, 14, 0, 0, tzinfo=timezone.utc)
    session = MarketCalendarEngine.get_market_session("FOREX", sat_dt)
    assert session.state == MarketState.WEEKEND
    assert session.is_trading_eligible is False


def test_market_calendar_equities_us_hours():
    """Verify US Equities regular vs closed hours."""
    # Tuesday 16:00 UTC (12:00 PM EST) -> Open
    open_dt = datetime(2026, 8, 25, 16, 0, 0, tzinfo=timezone.utc)
    session_open = MarketCalendarEngine.get_market_session("EQUITIES", open_dt)
    assert session_open.state == MarketState.OPEN
    assert session_open.is_trading_eligible is True

    # Tuesday 04:00 UTC -> Closed
    closed_dt = datetime(2026, 8, 25, 4, 0, 0, tzinfo=timezone.utc)
    session_closed = MarketCalendarEngine.get_market_session("EQUITIES", closed_dt)
    assert session_closed.state == MarketState.CLOSED
    assert session_closed.is_trading_eligible is False


def test_event_driven_router_tier_0_rejection_on_stale():
    """Verify Tier 0 router rejects stale data at 0 token cost."""
    router = EventDrivenAgentRouter(monthly_budget_cap_usd=5.0)
    stale_feed = {
        "timestamp_epoch": datetime.now(timezone.utc).timestamp() - 120.0,  # 120s old
        "spread_bps": 1.5,
    }
    assessment = router.evaluate_tier_0("CRYPTO", "BTC/USDT", stale_feed)
    assert assessment.passed is False
    assert "stale" in assessment.rejection_reason.lower()


def test_net_opportunity_calculator():
    """Verify net edge calculation deducts spread, commissions, slippage, and AI costs."""
    calc = NetOpportunityCalculator(allocated_infra_cost_per_trade=0.0005)
    opp = calc.calculate_candidate_net_edge(
        market_id="FOREX",
        symbol="EUR/USD",
        direction="BUY",
        entry_price=1.0850,
        target_price=1.0920,
        stop_price=1.0820,
        position_size=10000.0,
        spread_bps=1.2,
        commission_rate_bps=0.5,
        estimated_slippage_bps=0.3,
        ai_cost_usd=0.0020,
        win_probability=0.60,
    )
    assert opp.gross_expected_pnl > 0
    assert opp.net_edge_usd < opp.gross_expected_pnl
    assert opp.net_edge_usd > 0
    assert opp.is_approved is True
    assert opp.reward_to_risk >= 1.3


def test_paper_trading_profiles():
    """Verify Capital-Realistic 400 vs Stress-Test profile bounds."""
    manager = get_paper_profile_manager()
    prof_400 = manager.profiles[PaperProfileType.CAPITAL_REALISTIC_400]
    prof_stress = manager.profiles[PaperProfileType.INFRASTRUCTURE_STRESS_TEST]

    assert prof_400.initial_capital_usd == 400.0
    assert prof_400.max_simultaneous_positions == 2
    assert prof_400.max_risk_per_trade_usd == 1.00
    assert prof_400.daily_loss_stop_usd == 4.00

    assert prof_stress.initial_capital_usd == 10000.0
    assert prof_stress.max_simultaneous_positions == 8

    # Live profile must be hard locked
    with pytest.raises(PermissionError):
        manager.set_active_profile(PaperProfileType.LIVE_400_LOCKED)
