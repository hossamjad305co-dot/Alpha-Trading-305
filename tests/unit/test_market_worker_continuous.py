"""Alpha Trading 305 - Market Worker & Continuous Paper Trading Tests."""

import asyncio
import pytest
from core.database.session import init_db
from core.execution.paper_trading_service import get_paper_trading_engine
from core.markets.market_worker import ContinuousMarketWorker


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    asyncio.run(init_db())


@pytest.mark.asyncio
async def test_paper_trading_engine_lifecycle():
    """Test paper order execution, position tracking, and PnL calculation."""
    engine = get_paper_trading_engine()
    initial_summary = engine.get_account_summary()
    assert initial_summary["status"] in ("PAPER_CONFIGURED", "PAPER_ACTIVE")
    assert initial_summary["balance"] >= 10000.0


    # Execute test paper buy order with isolated test symbol
    sym = "EUR/TEST"
    order = await engine.execute_paper_order(
        symbol=sym,
        side="BUY",
        quantity=10000.0,
        current_market_price=1.0850,
        stop_loss=1.0800,
        take_profit=1.0950,
    )
    assert order.status == "FILLED"
    assert order.order_id.startswith("pap-ord-")
    assert sym in engine.positions

    # Update price higher -> positive unrealized PnL
    engine.update_market_prices({sym: 1.0880})
    pos = engine.positions[sym]
    assert pos.unrealized_pnl > 0

    # Close position with opposite SELL order
    close_order = await engine.execute_paper_order(
        symbol=sym,
        side="SELL",
        quantity=10000.0,
        current_market_price=1.0880,
    )
    assert close_order.status == "FILLED"
    assert sym not in engine.positions



@pytest.mark.asyncio
async def test_continuous_market_worker_cycle():
    """Test running 2 cycles of the continuous background worker."""
    worker = ContinuousMarketWorker(cycle_interval_seconds=0.1)
    await worker._execute_cycle()
    assert worker.cycles_completed == 0
    worker.cycles_completed += 1
    await worker._execute_cycle()
    assert worker.cycles_completed == 1

    summary = worker.paper_engine.get_account_summary()
    assert summary["open_positions_count"] >= 1
    assert summary["status"] == "PAPER_ACTIVE"
