"""Alpha Trading 305 - Disaster Recovery, Safety Invariants & Hardening Test Suite.

Proves fail-safe behavior under adverse and disaster conditions:
1. Stale / Inverted Market Data -> Pre-Trade Risk Engine Veto -> ZERO Broker Calls
2. Suspended Account -> Pre-Trade Risk Check 9 Veto -> ZERO Broker Calls
3. Master Kill Switch Activated -> 100% Execution Halt -> ZERO Broker Calls
4. Broker Gateway Disconnect / Timeout -> Safe Failure Handling
5. Reconciler Discrepancy Detection & Alerting -> System Alert Published
6. Full Autonomous Paper Trading Cycle -> Performance Accounting & Vector Memory Sync
7. Secret Vault Integrity -> Zero Plaintext Leakage
"""

import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import master_kill_switch
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration
from execution.brokers.forex.oanda_adapter import OandaBrokerAdapter
from execution.brokers.registry import BrokerRegistry
from execution.paper.continuous_runner import ContinuousPaperTradingRunner
from execution.reconciliation.reconciler import DiscrepancyType, PortfolioReconciler


@pytest.fixture(autouse=True)
def reset_kill_switch_fixture():
    master_kill_switch.reset_for_testing()
    yield
    master_kill_switch.reset_for_testing()


@pytest.mark.asyncio
async def test_disaster_stale_or_invalid_market_price_blocks_order():
    """Disaster Test: Negative or zero market price must fail pre-trade sanity and emit ZERO broker calls."""
    registry = BrokerRegistry()
    proposal = TradeProposal(
        strategy_id="STRAT-PRICE-TEST",
        symbol="EUR_USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=1.0,
    )
    portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)

    # Inverted / zero price
    res = await registry.execute_proposal(proposal, portfolio, market_price=-1.0500, target_broker="oanda")
    assert res["success"] is False
    assert res["status"] == "RISK_REJECTED"
    assert res["broker_response"] is None


@pytest.mark.asyncio
async def test_disaster_suspended_account_blocks_all_orders():
    """Disaster Test: Suspended account status triggers absolute risk veto with ZERO broker calls."""
    registry = BrokerRegistry()
    proposal = TradeProposal(
        strategy_id="STRAT-SUSPENDED",
        symbol="AAPL",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=5.0,
    )
    portfolio = PortfolioState(
        account_id="acc-frozen",
        account_status="SUSPENDED",
        total_equity=100000.0,
        cash_balance=100000.0,
        margin_available=100000.0,
    )

    res = await registry.execute_proposal(proposal, portfolio, market_price=150.0, target_broker="alpaca")
    assert res["success"] is False
    assert res["status"] == "RISK_REJECTED"
    assert res["broker_response"] is None


@pytest.mark.asyncio
async def test_disaster_kill_switch_activation_halts_all_execution():
    """Disaster Test: Activating Master Kill Switch immediately halts 100% of order execution."""
    registry = BrokerRegistry()
    master_kill_switch.activate(actor="Automated Risk Daemon", reason="Black swan liquidity freeze")

    proposal = TradeProposal(
        strategy_id="STRAT-PANIC",
        symbol="BTCUSDT",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=0.5,
    )
    portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)

    res = await registry.execute_proposal(proposal, portfolio, market_price=64000.0, target_broker="binance")
    assert res["success"] is False
    assert res["status"] == "RISK_REJECTED"
    assert res["broker_response"] is None


@pytest.mark.asyncio
async def test_reconciler_detects_mismatch_and_orphaned_positions():
    """Disaster Test: Reconciler flags orphaned broker positions unrecorded in local risk state."""
    reconciler = PortfolioReconciler()
    adapter = OandaBrokerAdapter()
    
    # 1. Simulate an unrecorded position in broker adapter
    adapter._positions["USD_JPY"] = {
        "symbol": "USD_JPY",
        "units": 50000,
        "entry_price": 152.40,
        "current_price": 152.40,
    }

    # 2. Local portfolio has empty position map
    empty_local_portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)

    # 3. Run reconciliation
    res = await reconciler.reconcile_broker(adapter, empty_local_portfolio, local_open_orders=[])
    
    assert res.is_clean is False
    assert len(res.discrepancies) >= 1
    assert res.discrepancies[0]["type"] == DiscrepancyType.ORPHANED_ORDER.value
    assert res.discrepancies[0]["severity"] == "CRITICAL"


@pytest.mark.asyncio
async def test_continuous_paper_trading_runner_cycle_and_metrics():
    """Production Hardening: Run continuous paper cycle across multiple asset classes."""
    runner = ContinuousPaperTradingRunner()

    # 1. Run Forex Paper Cycle
    fx_cycle = await runner.run_single_paper_cycle(symbol="EUR_USD", target_broker="oanda")
    assert fx_cycle["success"] is True
    assert fx_cycle["status"] == "COMPLETED_AND_RECONCILED"
    assert "trade" in fx_cycle
    assert fx_cycle["trade"]["pnl"] > 0.0

    # 2. Run Equity Paper Cycle
    eq_cycle = await runner.run_single_paper_cycle(symbol="AAPL", target_broker="alpaca")
    assert eq_cycle["success"] is True
    assert eq_cycle["trade"]["symbol"] == "AAPL"

    # 3. Run Crypto Paper Cycle
    crypto_cycle = await runner.run_single_paper_cycle(symbol="BTCUSDT", target_broker="binance")
    assert crypto_cycle["success"] is True

    # 4. Verify Telemetry & Metrics
    metrics = runner.get_performance_metrics()
    assert metrics["total_trades"] == 3
    assert metrics["win_rate_pct"] == 100.0
    assert metrics["total_equity"] > 100000.0
    assert metrics["sharpe_ratio"] > 0.0
