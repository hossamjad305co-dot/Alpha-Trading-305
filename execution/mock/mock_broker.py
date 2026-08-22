"""Alpha Trading 305 - Institutional Mock Broker & Fill Simulator.

Simulates exchange matching engine behavior, market/limit execution,
slippage modeling, commission accounting, and position tracking without real broker credentials.
"""

from datetime import datetime, timezone
import random
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, Field
from execution.state_machine import OrderState, OrderStateMachine


class MockFill(BaseModel):
    """Simulated execution fill record."""
    fill_id: str = Field(default_factory=lambda: f"fill-{uuid.uuid4().hex[:10]}")
    order_id: str
    symbol: str
    side: str
    quantity: float
    price: float
    commission: float
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MockBroker:
    """Simulated exchange broker adapter."""

    def __init__(
        self,
        commission_rate_bps: float = 5.0,  # 0.05%
        slippage_bps: float = 2.0,          # 0.02%
    ):
        self.commission_rate = commission_rate_bps / 10000.0
        self.slippage_rate = slippage_bps / 10000.0
        self.orders: Dict[str, Dict[str, Any]] = {}
        self.fills: List[MockFill] = []
        self.received_order_count: int = 0
        self.is_connected: bool = True

    def submit_order(
        self,
        client_order_id: str,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        market_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Submit and match an order on the simulated matching engine."""
        if not self.is_connected:
            raise ConnectionError("MockBroker is currently DISCONNECTED")

        self.received_order_count += 1
        order_id = f"mock-ord-{uuid.uuid4().hex[:8]}"

        ref_price = market_price or price or 100.0

        # Slippage calculation
        slippage_mult = (1.0 + self.slippage_rate) if side.upper() == "BUY" else (1.0 - self.slippage_rate)
        exec_price = round(ref_price * slippage_mult, 4)

        commission = round(quantity * exec_price * self.commission_rate, 4)

        order_record = {
            "order_id": order_id,
            "client_order_id": client_order_id,
            "symbol": symbol,
            "side": side.upper(),
            "order_type": order_type.upper(),
            "quantity": quantity,
            "filled_quantity": quantity,
            "avg_fill_price": exec_price,
            "commission": commission,
            "status": OrderState.FILLED.value,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.orders[order_id] = order_record

        fill = MockFill(
            order_id=order_id,
            symbol=symbol,
            side=side.upper(),
            quantity=quantity,
            price=exec_price,
            commission=commission,
        )
        self.fills.append(fill)

        return order_record

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an open simulated order."""
        if order_id in self.orders:
            self.orders[order_id]["status"] = OrderState.CANCELLED.value
            return True
        return False

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve order details by order ID."""
        return self.orders.get(order_id)

    def reset_for_testing(self) -> None:
        """Reset broker state for clean isolated test runs."""
        self.orders.clear()
        self.fills.clear()
        self.received_order_count = 0
        self.is_connected = True


# Global Singleton Mock Broker
mock_broker = MockBroker()
