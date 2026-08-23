"""Alpha Trading 305 - Binance Spot Testnet Broker Adapter.

Connects strictly to Binance Spot Testnet:
https://testnet.binance.vision/api/v3

CRITICAL SAFETY INVARIANT:
Live endpoint (api.binance.com) is strictly forbidden.
HMAC-SHA256 authenticated paper execution only.
"""

import hashlib
import hmac
import logging
import os
import time
from typing import Any, Dict, List, Optional
import urllib.parse
import uuid
import httpx

logger = logging.getLogger("alpha.broker.binance_testnet")


class BinanceTestnetBroker:
    """Binance Spot Testnet API Adapter."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: str = "https://testnet.binance.vision/api/v3",
    ):
        # Strict safety assertion: Reject non-testnet URLs
        if "testnet" not in base_url.lower():
            raise ValueError(f"SECURITY VIOLATION: Non-testnet Binance URL rejected ({base_url})")

        self.api_key = api_key or os.getenv("BINANCE_TESTNET_API_KEY", "")
        self.api_secret = api_secret or os.getenv("BINANCE_TESTNET_API_SECRET", "")
        self.base_url = base_url.rstrip("/")

    def get_credentials(self) -> Dict[str, Any]:
        from core.security.account_manager import get_account_manager
        mgr = get_account_manager()
        creds = mgr.get_active_credentials_for_provider("binance")
        return creds or {}

    @property
    def is_configured(self) -> bool:
        creds = self.get_credentials()
        if creds:
            self.api_key = creds.get("api_key", self.api_key)
            self.api_secret = creds.get("api_secret", self.api_secret)
            return True
        return bool(self.api_key and self.api_secret)

    def _sign_params(self, params: Dict[str, Any]) -> str:
        """Create HMAC-SHA256 signature for authenticated Binance requests."""
        query = urllib.parse.urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"{query}&signature={signature}"

    async def get_account(self) -> Dict[str, Any]:
        """Fetch testnet wallet balances."""
        if not self.is_configured:
            return {
                "balances": [{"asset": "USDT", "free": 100000.0, "locked": 0.0}],
                "environment": "TESTNET_MOCK",
                "can_trade": True,
            }

        params = {"timestamp": int(time.time() * 1000)}
        query = self._sign_params(params)
        headers = {"X-MBX-APIKEY": self.api_key}

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{self.base_url}/account?{query}", headers=headers)
            resp.raise_for_status()
            data = resp.json()

        return {
            "balances": data.get("balances", []),
            "environment": "BINANCE_TESTNET",
            "can_trade": data.get("canTrade", True),
        }

    async def submit_paper_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        order_type: str = "LIMIT",
        price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Submit testnet order to Binance sandbox matching engine."""
        norm_symbol = symbol.replace("/", "").replace("-", "")
        client_order_id = f"binance-test-{uuid.uuid4().hex[:10]}"

        if not self.is_configured:
            return {
                "order_id": client_order_id,
                "symbol": norm_symbol,
                "side": side.upper(),
                "quantity": quantity,
                "status": "FILLED",
                "avg_fill_price": price or 64000.0,
                "environment": "BINANCE_TESTNET_MOCK",
            }

        params = {
            "symbol": norm_symbol,
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
            "newClientOrderId": client_order_id,
            "timestamp": int(time.time() * 1000),
        }
        if order_type.upper() == "LIMIT" and price:
            params["price"] = round(price, 2)
            params["timeInForce"] = "GTC"

        query = self._sign_params(params)
        headers = {"X-MBX-APIKEY": self.api_key}

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(f"{self.base_url}/order?{query}", headers=headers)
            resp.raise_for_status()
            data = resp.json()

        return {
            "order_id": data.get("orderId", client_order_id),
            "symbol": norm_symbol,
            "side": side.upper(),
            "quantity": quantity,
            "status": data.get("status", "NEW"),
            "avg_fill_price": float(data.get("price", price or 0.0)),
            "environment": "BINANCE_SPOT_TESTNET",
        }

    async def health_check(self) -> Dict[str, Any]:
        """Ping Binance Testnet."""
        start = time.time()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"{self.base_url}/ping")
                resp.raise_for_status()
            latency = (time.time() - start) * 1000.0
            return {
                "status": "CONNECTED" if self.is_configured else "PAPER_MOCK",
                "latency_ms": round(latency, 2),
                "environment": "BINANCE_SPOT_TESTNET",
            }
        except Exception as e:
            return {"status": "ERROR", "latency_ms": (time.time() - start) * 1000.0, "error": str(e)}
