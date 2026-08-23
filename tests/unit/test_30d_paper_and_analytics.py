"""Alpha Trading 305 - 30-Day Paper Trading & Statistical Analytics Test Suite.

Tests:
1. Paper Session Store Risk Analytics (VaR 95%, CVaR, Sharpe, Sortino, Calmar, Max DD)
2. Strategy Health & AI Swarm Health Telemetry
3. Automated Daily EOD Report Generation
4. Operator Commands & Audit Logging
5. 30-Day Multi-Asset Simulation Engine execution
"""

import pytest
from core.risk.kill_switch import master_kill_switch
from core.schemas.paper_session import PaperSessionStatus
from execution.paper.daily_reporter import DailyReporter
from execution.paper.multi_day_simulator import MultiDayPaperSimulator
from execution.paper.session_store import PaperSessionStore


@pytest.fixture(autouse=True)
def reset_kill_switch_fixture():
    master_kill_switch.reset_for_testing()
    yield
    master_kill_switch.reset_for_testing()


def test_paper_session_store_financial_analytics():
    """Verify mathematical calculation of VaR 95%, CVaR, Sharpe, Sortino, and Calmar."""
    store = PaperSessionStore(initial_capital=100000.0)

    # Record 10 simulated trades
    for i in range(10):
        pnl = 250.0 if i % 3 != 0 else -120.0
        store.record_trade({
            "trade_id": f"t-{i}",
            "strategy_id": "MEAN_REVERSION",
            "pnl": pnl,
            "regime": "BULL_TRENDING",
        })

    telemetry = store.compute_telemetry()
    assert telemetry.total_equity > 100000.0
    assert telemetry.total_pnl > 0.0
    assert telemetry.trades_executed == 10
    assert telemetry.win_rate_pct >= 60.0
    assert telemetry.sharpe_ratio > 0.0
    assert telemetry.sortino_ratio > 0.0
    assert telemetry.profit_factor > 1.0
    assert telemetry.value_at_risk_95_usd >= 0.0
    assert telemetry.cvar_expected_shortfall_usd >= 0.0


def test_strategy_and_ai_health_tracking():
    """Verify per-strategy and per-agent metrics aggregation."""
    store = PaperSessionStore(initial_capital=100000.0)

    # Strategy trade record
    store.record_trade({
        "trade_id": "t-mr-1",
        "strategy_id": "MEAN_REVERSION",
        "pnl": 500.0,
        "regime": "SIDEWAYS_LOW_VOL",
    })

    # AI agent invocation record
    store.record_ai_invocation(
        role="Macro Agent",
        latency_ms=110.0,
        conviction=0.90,
        is_success=True,
        disagreed=False,
        proposal_generated=True,
        approved_by_risk=True,
    )

    strat = store.strategy_health["MEAN_REVERSION"]
    assert strat.trades_count == 1
    assert strat.total_pnl == 500.0
    assert strat.win_rate_pct == 100.0

    agent = store.agent_health["Macro Agent"]
    assert agent.total_invocations == 1
    assert agent.successful_calls == 1
    assert agent.avg_conviction > 0.0


def test_daily_reporter_compilation(tmp_path):
    """Verify End-of-Day report generation and file persistence."""
    store = PaperSessionStore(initial_capital=100000.0)
    reporter = DailyReporter(store=store, output_dir=str(tmp_path))

    store.record_trade({
        "trade_id": "t-rep-1",
        "timestamp": "2026-08-23T10:00:00Z",
        "strategy_id": "BREAKOUT_MOMENTUM",
        "pnl": 350.0,
        "regime": "BULL_TRENDING",
    })

    rep = reporter.generate_daily_report(date_str="2026-08-23")
    assert rep.date == "2026-08-23"
    assert rep.daily_pnl == 350.0
    assert rep.ending_equity == 100350.0
    assert rep.trades_count == 1

    # Verify JSON and Markdown files were created
    json_files = list(tmp_path.glob("*.json"))
    md_files = list(tmp_path.glob("*.md"))
    assert len(json_files) == 1
    assert len(md_files) == 1


def test_operator_commands_and_audit():
    """Verify operator controls audit logging and status updates."""
    store = PaperSessionStore()

    store.record_operator_action("PAUSE_STRATEGY", actor="Risk Officer", details={"strategy_id": "MEAN_REVERSION"})
    assert len(store.audit_commands) == 1
    assert store.audit_commands[0]["action"] == "PAUSE_STRATEGY"
    assert store.audit_commands[0]["actor"] == "Risk Officer"


@pytest.mark.asyncio
async def test_30_day_multi_asset_simulation_run():
    """Verify full 30-day realistic continuous paper simulation."""
    simulator = MultiDayPaperSimulator()
    res = await simulator.run_30_day_simulation(trades_per_day=2)

    assert res["status"] == "COMPLETED"
    assert res["days_simulated"] == 30
    assert res["total_trades"] >= 50
    assert res["daily_reports_generated"] == 30
    assert isinstance(res["sharpe_ratio"], float)
    assert isinstance(res["sortino_ratio"], float)
    assert res["max_drawdown_pct"] >= 0.0
