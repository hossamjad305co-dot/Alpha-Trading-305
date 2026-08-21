"""Alpha Trading 305 - Full Paper Trading Broker & Order Matching Simulation."""

from datetime import datetime, timezone
import uuid
from typing import Any, Dict, List, Optional
from core.domain.entities import OrderSide, OrderStatus, OrderType, RiskDecision
from core.events.bus import Event, EventType, get_event_bus
from risk.engine import RiskEngine


class PaperBroker:
    """In-memory and persistent Paper Broker simulating realistic exchange mechanics."""

    def __init__(self, initial_capital: float = 100000.0, risk_engine: Optional[RiskEngine] = None):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, Dict[str, Any]] = {}  # symbol -> position dict
        self.orders: Dict[str, Dict[str, Any]] = {}     # order_id -> order dict
        self.trade_history: List[Dict[str, Any]] = []
        self.risk_engine = risk_engine or RiskEngine()
        self.event_bus = get_event_bus()

    def get_portfolio_summary(self, current_market_prices: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """Compute NAV, cash, margin, and unrealized/realized PnL."""
        market_prices = current_market_prices or {}
        unrealized_pnl = 0.0
        positions_market_value = 0.0

        for symbol, pos in self.positions.items():
            curr_price = market_prices.get(symbol, pos.get("entry_price", 100.0))
            pos["current_price"] = curr_price
            qty = pos["quantity"]
            entry = pos["entry_price"]
            pnl = (curr_price - entry) * qty
            pos["unrealized_pnl"] = round(pnl, 2)
            pos["pnl_pct"] = round(((curr_price - entry) / (entry + 1e-9)) * 100, 2)
            unrealized_pnl += pnl
            positions_market_value += qty * curr_price

        total_equity = self.cash + positions_market_value
        total_pnl = total_equity - self.initial_capital
        total_pnl_pct = (total_pnl / self.initial_capital) * 100

        return {
            "total_equity": round(total_equity, 2),
            "cash": round(self.cash, 2),
            "margin_used": round(positions_market_value, 2),
            "unrealized_pnl": round(unrealized_pnl, 2),
            "realized_pnl": round(sum(t.get("pnl", 0.0) for t in self.trade_history), 2),
            "total_pnl_pct": round(total_pnl_pct, 2),
            "positions_count": len([p for p in self.positions.values() if p["quantity"] > 0]),
            "is_paper": True,
            "live_execution_enabled": False,
        }

    async def submit_order(
        self,
        symbol: str,
        side: OrderSide,
        quantity: float,
        order_type: OrderType = OrderType.MARKET,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        current_market_price: float = 100.0,
    ) -> Dict[str, Any]:
        """Submit and validate order through Deterministic Risk Engine before simulated execution."""
        order_id = f"ord-{uuid.uuid4().hex[:10]}"
        now = datetime.now(timezone.utc).isoformat()

        # Calculate current equity
        portfolio = self.get_portfolio_summary({symbol: current_market_price})
        equity = portfolio["total_equity"]

        # Run Deterministic Risk Check
        risk_eval = self.risk_engine.evaluate_order(
            symbol=symbol,
            side=side,
            quantity=quantity,
            price=current_market_price,
            portfolio_equity=equity,
            cash_available=self.cash,
            current_positions=self.positions,
        )

        if risk_eval.decision == RiskDecision.BLOCK:
            order_record = {
                "id": order_id,
                "order_id": order_id,
                "symbol": symbol,
                "side": side.value if isinstance(side, OrderSide) else str(side),
                "order_type": order_type.value if isinstance(order_type, OrderType) else str(order_type),
                "quantity": quantity,
                "limit_price": limit_price,
                "stop_price": stop_price,
                "status": OrderStatus.REJECTED.value,
                "filled_quantity": 0.0,
                "avg_fill_price": 0.0,
                "is_paper": True,
                "submitted_at": now,
                "reject_reasons": risk_eval.reasons,
            }
            self.orders[order_id] = order_record
            await self.event_bus.publish(Event(
                event_id=str(uuid.uuid4()),
                event_type=EventType.ORDER_REJECTED,
                payload=order_record,
            ))
            return order_record

        # Use approved quantity (potentially reduced by Risk Engine)
        approved_qty = risk_eval.approved_size
        execution_price = current_market_price

        # Simulate immediate fill for MARKET orders
        if order_type == OrderType.MARKET:
            if side == OrderSide.BUY:
                cost = approved_qty * execution_price
                self.cash -= cost
                if symbol not in self.positions:
                    self.positions[symbol] = {
                        "symbol": symbol,
                        "side": "LONG",
                        "quantity": approved_qty,
                        "entry_price": execution_price,
                        "current_price": execution_price,
                        "unrealized_pnl": 0.0,
                        "pnl_pct": 0.0,
                        "is_paper": True,
                    }
                else:
                    # Update weighted entry price
                    old_qty = self.positions[symbol]["quantity"]
                    old_entry = self.positions[symbol]["entry_price"]
                    new_qty = old_qty + approved_qty
                    new_entry = ((old_qty * old_entry) + (approved_qty * execution_price)) / (new_qty + 1e-9)
                    self.positions[symbol]["quantity"] = new_qty
                    self.positions[symbol]["entry_price"] = new_entry

            elif side == OrderSide.SELL:
                if symbol in self.positions and self.positions[symbol]["quantity"] > 0:
                    sold_qty = min(approved_qty, self.positions[symbol]["quantity"])
                    proceeds = sold_qty * execution_price
                    self.cash += proceeds
                    entry_p = self.positions[symbol]["entry_price"]
                    pnl = (execution_price - entry_p) * sold_qty

                    self.trade_history.append({
                        "order_id": order_id,
                        "symbol": symbol,
                        "quantity": sold_qty,
                        "entry_price": entry_p,
                        "exit_price": execution_price,
                        "pnl": round(pnl, 2),
                        "timestamp": now,
                    })

                    self.positions[symbol]["quantity"] -= sold_qty
                    if self.positions[symbol]["quantity"] <= 0:
                        del self.positions[symbol]

            order_record = {
                "id": order_id,
                "order_id": order_id,
                "symbol": symbol,
                "side": side.value if isinstance(side, OrderSide) else str(side),
                "order_type": order_type.value if isinstance(order_type, OrderType) else str(order_type),
                "quantity": approved_qty,
                "limit_price": limit_price,
                "stop_price": stop_price,
                "status": OrderStatus.FILLED.value,
                "filled_quantity": approved_qty,
                "avg_fill_price": execution_price,
                "is_paper": True,
                "submitted_at": now,
                "risk_adjustment": risk_eval.reasons,
            }
            self.orders[order_id] = order_record
            await self.event_bus.publish(Event(
                event_id=str(uuid.uuid4()),
                event_type=EventType.ORDER_FILLED,
                payload=order_record,
            ))
            return order_record

        # For Limit/Stop orders, record as SUBMITTED pending tick trigger
        order_record = {
            "id": order_id,
            "order_id": order_id,
            "symbol": symbol,
            "side": side.value if isinstance(side, OrderSide) else str(side),
            "order_type": order_type.value if isinstance(order_type, OrderType) else str(order_type),
            "quantity": approved_qty,
            "limit_price": limit_price,
            "stop_price": stop_price,
            "status": OrderStatus.SUBMITTED.value,
            "filled_quantity": 0.0,
            "avg_fill_price": 0.0,
            "is_paper": True,
            "submitted_at": now,
        }
        self.orders[order_id] = order_record
        return order_record

    def reset_portfolio(self) -> None:
        """Reset paper trading portfolio back to clean initial capital."""
        self.cash = self.initial_capital
        self.positions.clear()
        self.orders.clear()
        self.trade_history.clear()
        self.risk_engine.reset_circuit_breaker()


_paper_broker_instance: Optional[PaperBroker] = None


def get_paper_broker() -> PaperBroker:
    """Singleton accessor for PaperBroker."""
    global _paper_broker_instance
    if _paper_broker_instance is None:
        _paper_broker_instance = PaperBroker()
    return _paper_broker_instance
