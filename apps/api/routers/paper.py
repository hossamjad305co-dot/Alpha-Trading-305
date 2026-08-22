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

