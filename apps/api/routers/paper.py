"""Alpha Trading 305 - Paper Trading API Router."""

from typing import Any, Dict, List
from fastapi import APIRouter, HTTPException
from core.domain.entities import OrderSide, OrderType
from core.schemas.execution import (
    OrderResponse,
    OrderSubmitRequest,
    PortfolioSummaryResponse,
    PositionResponse,
)
from data.market.market_manager import get_market_data_manager
from execution.paper.paper_broker import get_paper_broker

router = APIRouter(prefix="/paper", tags=["Paper Trading Console"])


@router.get("/portfolio", response_model=PortfolioSummaryResponse)
async def get_portfolio():
    """Return live paper trading portfolio NAV, cash, and PnL metrics."""
    broker = get_paper_broker()
    market_mgr = get_market_data_manager()
    prices = {p["symbol"]: p["price"] for p in market_mgr.get_all_prices()}
    summary = broker.get_portfolio_summary(current_market_prices=prices)
    return PortfolioSummaryResponse(**summary)


@router.get("/positions", response_model=List[PositionResponse])
async def get_positions():
    """Return all active paper portfolio positions."""
    broker = get_paper_broker()
    market_mgr = get_market_data_manager()
    prices = {p["symbol"]: p["price"] for p in market_mgr.get_all_prices()}
    broker.get_portfolio_summary(current_market_prices=prices)

    results = []
    for sym, pos in broker.positions.items():
        if pos.get("quantity", 0) > 0:
            results.append(PositionResponse(
                id=f"pos-{sym}",
                symbol=sym,
                side=pos.get("side", "LONG"),
                quantity=pos["quantity"],
                entry_price=pos["entry_price"],
                current_price=pos["current_price"],
                unrealized_pnl=pos["unrealized_pnl"],
                realized_pnl=0.0,
                pnl_pct=pos["pnl_pct"],
                is_paper=True,
                updated_at="Just now",
            ))
    return results


@router.get("/orders", response_model=List[OrderResponse])
async def get_orders():
    """Return full order history for paper trading."""
    broker = get_paper_broker()
    orders = list(broker.orders.values())
    return [
        OrderResponse(
            id=o["id"],
            order_id=o["order_id"],
            symbol=o["symbol"],
            side=OrderSide(o["side"]),
            order_type=OrderType(o["order_type"]),
            quantity=o["quantity"],
            limit_price=o.get("limit_price"),
            stop_price=o.get("stop_price"),
            status=o["status"],
            filled_quantity=o.get("filled_quantity", 0.0),
            avg_fill_price=o.get("avg_fill_price", 0.0),
            is_paper=True,
            submitted_at=o["submitted_at"],
        )
        for o in reversed(orders)
    ]


@router.post("/orders", response_model=OrderResponse)
async def submit_paper_order(req: OrderSubmitRequest):
    """Submit simulated order through Deterministic Risk Engine to Paper Broker."""
    broker = get_paper_broker()
    market_mgr = get_market_data_manager()
    curr_price = market_mgr.get_latest_price(req.symbol)["price"]

    order = await broker.submit_order(
        symbol=req.symbol,
        side=req.side,
        quantity=req.quantity,
        order_type=req.order_type,
        limit_price=req.limit_price,
        stop_price=req.stop_price,
        current_market_price=curr_price,
    )

    return OrderResponse(
        id=order["id"],
        order_id=order["order_id"],
        symbol=order["symbol"],
        side=OrderSide(order["side"]),
        order_type=OrderType(order["order_type"]),
        quantity=order["quantity"],
        limit_price=order.get("limit_price"),
        stop_price=order.get("stop_price"),
        status=order["status"],
        filled_quantity=order.get("filled_quantity", 0.0),
        avg_fill_price=order.get("avg_fill_price", 0.0),
        is_paper=True,
        submitted_at=order["submitted_at"],
    )


@router.post("/flatten")
async def flatten_all_positions():
    """Emergency flatten: Liquidate all active paper trading positions to cash."""
    broker = get_paper_broker()
    market_mgr = get_market_data_manager()
    prices = {p["symbol"]: p["price"] for p in market_mgr.get_all_prices()}
    flattened = []

    for sym, pos in list(broker.positions.items()):
        qty = pos.get("quantity", 0.0)
        if qty > 0:
            price = prices.get(sym, pos.get("current_price", 100.0))
            await broker.submit_order(
                symbol=sym,
                side=OrderSide.SELL,
                quantity=qty,
                order_type=OrderType.MARKET,
                current_market_price=price,
            )
            flattened.append({"symbol": sym, "liquidated_quantity": qty, "price": price})

    return {
        "status": "FLATTENED",
        "liquidated_positions_count": len(flattened),
        "details": flattened,
    }



@router.post("/reset")
async def reset_paper_trading():
    """Reset paper trading portfolio back to clean $100,000 baseline."""
    broker = get_paper_broker()
    broker.reset_portfolio()
    return {"status": "success", "message": "Paper portfolio reset to $100,000.00 initial capital."}


@router.post("/run-cycle")
async def run_paper_cycle(symbol: str = "EUR_USD", broker: str = "oanda") -> Dict[str, Any]:
    """Execute complete autonomous paper trading cycle with risk gate, execution, autopsy, and reconciliation."""
    from execution.paper.continuous_runner import get_paper_runner
    runner = get_paper_runner()
    return await runner.run_single_paper_cycle(symbol=symbol, target_broker=broker)


@router.get("/metrics")
async def get_paper_metrics() -> Dict[str, Any]:
    """Return institutional performance metrics (Sharpe, Sortino, PnL, Drawdown, Reconciled trades)."""
    from execution.paper.continuous_runner import get_paper_runner
    runner = get_paper_runner()
    return runner.get_performance_metrics()


@router.get("/reconciliation")
async def get_reconciliation_history() -> List[Dict[str, Any]]:
    """Return two-way broker reconciliation audit logs."""
    from execution.reconciliation.reconciler import get_portfolio_reconciler
    reconciler = get_portfolio_reconciler()
    return reconciler.get_latest_reconciliation_status()


@router.post("/session/start")
async def start_paper_session(actor: str = "Operator") -> Dict[str, Any]:
    """Start autonomous continuous paper trading session."""
    from execution.paper.session_store import PaperSessionStatus, get_paper_session_store
    store = get_paper_session_store()
    store.status = PaperSessionStatus.RUNNING
    store.record_operator_action("START_SESSION", actor=actor, details={"session_id": store.session_id})
    return {"status": "RUNNING", "session_id": store.session_id, "message": "Paper trading session is now active."}


@router.post("/session/stop")
async def stop_paper_session(actor: str = "Operator") -> Dict[str, Any]:
    """Stop autonomous continuous paper trading session."""
    from execution.paper.session_store import PaperSessionStatus, get_paper_session_store
    store = get_paper_session_store()
    store.status = PaperSessionStatus.PAUSED
    store.record_operator_action("STOP_SESSION", actor=actor, details={"session_id": store.session_id})
    return {"status": "PAUSED", "session_id": store.session_id, "message": "Paper trading session paused."}


@router.post("/strategies/{strategy_id}/pause")
async def pause_strategy(strategy_id: str, actor: str = "Operator") -> Dict[str, Any]:
    """Pause execution for a specific quant strategy."""
    from execution.paper.session_store import get_paper_session_store
    store = get_paper_session_store()
    store.paused_strategies.add(strategy_id)
    if strategy_id in store.strategy_health:
        store.strategy_health[strategy_id].is_active = False
    store.record_operator_action("PAUSE_STRATEGY", actor=actor, details={"strategy_id": strategy_id})
    return {"status": "PAUSED", "strategy_id": strategy_id}


@router.post("/strategies/{strategy_id}/resume")
async def resume_strategy(strategy_id: str, actor: str = "Operator") -> Dict[str, Any]:
    """Resume execution for a specific quant strategy."""
    from execution.paper.session_store import get_paper_session_store
    store = get_paper_session_store()
    store.paused_strategies.discard(strategy_id)
    if strategy_id in store.strategy_health:
        store.strategy_health[strategy_id].is_active = True
    store.record_operator_action("RESUME_STRATEGY", actor=actor, details={"strategy_id": strategy_id})
    return {"status": "ACTIVE", "strategy_id": strategy_id}


@router.post("/brokers/{broker_id}/pause")
async def pause_broker(broker_id: str, actor: str = "Operator") -> Dict[str, Any]:
    """Pause routing to a specific broker adapter."""
    from execution.paper.session_store import get_paper_session_store
    store = get_paper_session_store()
    store.paused_brokers.add(broker_id)
    store.record_operator_action("PAUSE_BROKER", actor=actor, details={"broker_id": broker_id})
    return {"status": "PAUSED", "broker_id": broker_id}


@router.post("/brokers/{broker_id}/resume")
async def resume_broker(broker_id: str, actor: str = "Operator") -> Dict[str, Any]:
    """Resume routing to a specific broker adapter."""
    from execution.paper.session_store import get_paper_session_store
    store = get_paper_session_store()
    store.paused_brokers.discard(broker_id)
    store.record_operator_action("RESUME_BROKER", actor=actor, details={"broker_id": broker_id})
    return {"status": "ACTIVE", "broker_id": broker_id}


@router.post("/reconcile-now")
async def reconcile_all_brokers_now() -> Dict[str, Any]:
    """Trigger immediate two-way reconciliation across all 17 registered broker adapters."""
    from core.schemas.risk import PortfolioState
    from execution.brokers.registry import get_broker_registry
    from execution.paper.session_store import get_paper_session_store
    from execution.reconciliation.reconciler import get_portfolio_reconciler

    registry = get_broker_registry()
    reconciler = get_portfolio_reconciler()
    store = get_paper_session_store()

    portfolio = PortfolioState(
        total_equity=store.current_equity,
        cash_balance=store.cash_balance,
        margin_available=store.margin_available,
    )

    results = []
    for broker_id in registry.list_brokers():
        adapter = registry.get_adapter(broker_id)
        res = await reconciler.reconcile_broker(adapter, portfolio, local_open_orders=[])
        results.append(res.to_dict())

    return {"status": "RECONCILIATION_COMPLETED", "brokers_reconciled": len(results), "results": results}


@router.post("/simulate-30d")
async def run_30_day_simulation_endpoint() -> Dict[str, Any]:
    """Run full 30-day realistic continuous paper simulation with diverse market regimes and fault injection."""
    from execution.paper.multi_day_simulator import get_multi_day_simulator
    simulator = get_multi_day_simulator()
    return await simulator.run_30_day_simulation(trades_per_day=4)


@router.get("/telemetry")
async def get_session_telemetry() -> Dict[str, Any]:
    """Return institutional mathematical telemetry (VaR, CVaR, Sharpe, Sortino, Calmar, Exposure)."""
    from execution.paper.session_store import get_paper_session_store
    store = get_paper_session_store()
    return store.compute_telemetry().model_dump()


@router.get("/strategies/health")
async def get_strategies_health() -> Dict[str, Any]:
    """Return performance and risk breakdown for each quantitative strategy."""
    from execution.paper.session_store import get_paper_session_store
    store = get_paper_session_store()
    return {k: v.model_dump() for k, v in store.strategy_health.items()}


@router.get("/agents/health")
async def get_agents_health() -> Dict[str, Any]:
    """Return execution metrics and disagreement statistics for each swarm agent."""
    from execution.paper.session_store import get_paper_session_store
    store = get_paper_session_store()
    return {k: v.model_dump() for k, v in store.agent_health.items()}


@router.get("/daily-reports")
async def get_daily_reports() -> List[Dict[str, Any]]:
    """Return all historical End-of-Day (EOD) audit reports."""
    from execution.paper.session_store import get_paper_session_store
    store = get_paper_session_store()
    return [r.model_dump() for r in store.daily_reports]


