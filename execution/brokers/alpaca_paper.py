"""Alpha Trading 305 - Alpaca Paper Trading Broker Adapter.

Connects strictly to Alpaca's Paper Trading sandbox endpoint:
https://paper-api.alpaca.markets/v2

CRITICAL SAFETY INVARIANT:
Live endpoint (api.alpaca.markets) is strictly forbidden.
ENABLE_LIVE_EXECUTION=false is permanently enforced.
"""

import logging
import os
import time
from typing import Any, Dict, List, Optional
import uuid
import httpx

logger = logging.getLogger("alpha.broker.alpaca_paper")


class AlpacaPaperBroker:
    """Alpaca Paper Trading REST Adapter."""

    def __init__(
        self,
        api_key_id: Optional[str] = None,
        secret_key: Optional[str] = None,
        base_url: str = "https://paper-api.alpaca.markets/v2",
    ):
        # Strict safety assertion: Reject any live URL
        if "paper" not in base_url.lower():
            raise ValueError(f"SECURITY VIOLATION: Non-paper Alpaca URL rejected ({base_url})")

        self.api_key_id = api_key_id or os.getenv("ALPACA_API_KEY", "")
        self.secret_key = secret_key or os.getenv("ALPACA_SECRET_KEY", "")
        self.base_url = base_url.rstrip("/")

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key_id and self.secret_key)

    def _get_headers(self) -> Dict[str, str]:
        return {
            "APCA-API-KEY-ID": self.api_key_id,
            "APCA-API-SECRET-KEY": self.secret_key,
            "Content-Type": "application/json",
        }

    async def get_account(self) -> Dict[str, Any]:
        """Fetch paper trading account equity and buying power."""
        if not self.is_configured:
            # Deterministic paper mock fallback
            return {
                "equity": 100000.0,
                "cash": 100000.0,
                "buying_power": 200000.0,
                "status": "ACTIVE_PAPER_MOCK",
                "currency": "USD",
            }

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{self.base_url}/account", headers=self._get_headers())
            resp.raise_for_status()
            data = resp.json()

        return {
            "equity": float(data.get("equity", 100000.0)),
            "cash": float(data.get("cash", 100000.0)),
            "buying_power": float(data.get("buying_power", 200000.0)),
            "status": data.get("status", "ACTIVE_PAPER"),
            "currency": data.get("currency", "USD"),
        }

    async def submit_paper_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        order_type: str = "market",
        limit_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Submit a paper order to Alpaca paper matching engine."""
        client_order_id = f"alpaca-paper-{uuid.uuid4().hex[:10]}"

        if not self.is_configured:
            # Deterministic simulation execution
            return {
                "order_id": client_order_id,
                "client_order_id": client_order_id,
                "symbol": symbol,
                "side": side.lower(),
                "quantity": quantity,
                "order_type": order_type.lower(),
                "status": "FILLED",
                "avg_fill_price": limit_price or 150.0,
                "environment": "PAPER_SIMULATED",
            }

        payload = {
            "symbol": symbol,
            "qty": str(quantity),
            "side": side.lower(),
            "type": order_type.lower(),
            "time_in_force": "gtc",
            "client_order_id": client_order_id,
        }
        if limit_price and order_type.lower() == "limit":
            payload["limit_price"] = str(round(limit_price, 2))

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(f"{self.base_url}/orders", headers=self._get_headers(), json=payload)
            resp.raise_for_status()
            data = resp.json()

        return {
            "order_id": data.get("id", client_order_id),
            "client_order_id": client_order_id,
            "symbol": symbol,
            "side": side.lower(),
            "quantity": quantity,
            "order_type": order_type.lower(),
            "status": data.get("status", "ACCEPTED"),
            "avg_fill_price": float(data.get("filled_avg_price", limit_price or 0.0)),
            "environment": "ALPACA_PAPER_SANDBOX",
        }

    async def health_check(self) -> Dict[str, Any]:
        """Test reachability of Alpaca Paper API."""
        if not self.is_configured:
            return {"status": "NOT_CONFIGURED", "latency_ms": 0.0, "environment": "PAPER_MOCK"}
        start = time.time()
        try:
            acc = await self.get_account()
            latency = (time.time() - start) * 1000.0
            return {"status": "CONNECTED", "latency_ms": round(latency, 2), "environment": "ALPACA_PAPER_SANDBOX"}
        except Exception as e:
            return {"status": "ERROR", "latency_ms": (time.time() - start) * 1000.0, "error": str(e)}
