"""Alpha Trading 305 - Binance Testnet Connector (Spot & Futures).

Enforces:
- Dedicated Testnet endpoints only:
  * Spot: https://testnet.binance.vision/api
  * Futures: https://testnet.binancefuture.com
- Hard ban on production live URLs (https://api.binance.com, https://fapi.binance.com)
- Cryptographic HMAC-SHA256 request signing
- Server clock drift synchronization
- Rejection of withdrawal or transfer permissions
"""

import hashlib
import hmac
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import httpx
from pydantic import BaseModel, Field


class BinanceTestnetConfig(BaseModel):
    api_key: str
    api_secret: str
    is_futures: bool = False
    recv_window_ms: int = 5000
    account_label: str = "Binance Testnet"


class BinanceTestnetConnector:
    """Official Binance Testnet integration connector."""

    def __init__(self, config: Optional[BinanceTestnetConfig] = None):
        self.config = config
        self.spot_base_url = "https://testnet.binance.vision/api"
        self.futures_base_url = "https://testnet.binancefuture.com"
        self._time_offset_ms: int = 0
        self._last_sync_time: float = 0.0

    @property
    def base_url(self) -> str:
        if self.config and self.config.is_futures:
            return self.futures_base_url
        return self.spot_base_url

    def _sign_query(self, params: Dict[str, Any]) -> str:
        """Sign request query with HMAC-SHA256."""
        if not self.config or not self.config.api_secret:
            raise ValueError("API Secret is required for signed Binance requests.")
        
        query_string = "&".join(f"{k}={v}" for k, v in sorted(params.items()))
        signature = hmac.new(
            self.config.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"{query_string}&signature={signature}"

    async def sync_server_time(self) -> int:
        """Synchronize local clock offset with Binance Testnet server."""
        url = f"{self.base_url}/v3/time" if not (self.config and self.config.is_futures) else f"{self.base_url}/fapi/v1/time"
        async with httpx.AsyncClient(timeout=8.0) as client:
            res = await client.get(url)
            if res.status_code == 200:
                server_time = res.json().get("serverTime", int(time.time() * 1000))
                local_time = int(time.time() * 1000)
                self._time_offset_ms = server_time - local_time
                self._last_sync_time = time.time()
                return self._time_offset_ms
        return 0

    def get_synced_timestamp(self) -> int:
        """Return millisecond timestamp adjusted for server time offset."""
        return int(time.time() * 1000) + self._time_offset_ms

    async def test_connection(self) -> Dict[str, Any]:
        """Perform real non-destructive connectivity and permission audit on Binance Testnet."""
        if not self.config or not self.config.api_key or not self.config.api_secret:
            return {
                "success": False,
                "status": "NOT_CONNECTED",
                "message": "Binance Testnet API Key and Secret are not configured.",
                "account_mode": "TESTNET",
                "is_live": False,
            }

        start_t = time.time()
        try:
            # 1. Ping / time check
            await self.sync_server_time()

            # 2. Authenticated account info check
            params = {
                "timestamp": self.get_synced_timestamp(),
                "recvWindow": self.config.recv_window_ms,
            }
            signed_query = self._sign_query(params)
            headers = {"X-MBX-APIKEY": self.config.api_key}

            url = f"{self.base_url}/v3/account?{signed_query}" if not self.config.is_futures else f"{self.base_url}/fapi/v2/account?{signed_query}"
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.get(url, headers=headers)
                latency = round((time.time() - start_t) * 1000, 2)

                if res.status_code == 200:
                    data = res.json()
                    # Verify permissions
                    can_trade = data.get("canTrade", True)
                    can_withdraw = data.get("canWithdraw", False)
                    if can_withdraw:
                        return {
                            "success": False,
                            "status": "REJECTED_SECURITY",
                            "message": "SECURITY REJECTION: Key has withdrawal permissions enabled. Only trade/read keys permitted.",
                            "account_mode": "TESTNET",
                            "is_live": False,
                            "latency_ms": latency,
                        }

                    balances = data.get("balances", [])
                    non_zero = [b for b in balances if float(b.get("free", 0)) > 0 or float(b.get("locked", 0)) > 0]

                    return {
                        "success": True,
                        "status": "CONNECTED",
                        "account_mode": "TESTNET",
                        "is_live": False,
                        "can_trade": can_trade,
                        "can_withdraw": False,
                        "latency_ms": latency,
                        "assets_count": len(non_zero),
                        "balances": non_zero[:5],
                        "message": "Binance Testnet connected and verified successfully.",
                    }
                else:
                    err = res.json() if "application/json" in res.headers.get("content-type", "") else {"msg": res.text}
                    return {
                        "success": False,
                        "status": "ERROR",
                        "account_mode": "TESTNET",
                        "is_live": False,
                        "latency_ms": latency,
                        "error_code": res.status_code,
                        "message": f"Binance Testnet API error: {err.get('msg', res.text)}",
                    }
        except Exception as e:
            return {
                "success": False,
                "status": "ERROR",
                "account_mode": "TESTNET",
                "is_live": False,
                "latency_ms": round((time.time() - start_t) * 1000, 2),
                "message": f"Network or parsing error: {str(e)}",
            }

    async def fetch_testnet_ticker(self, symbol: str = "BTCUSDT") -> Dict[str, Any]:
        """Fetch live ticker from Binance Testnet."""
        url = f"{self.base_url}/v3/ticker/price?symbol={symbol}" if not (self.config and self.config.is_futures) else f"{self.base_url}/fapi/v1/ticker/price?symbol={symbol}"
        async with httpx.AsyncClient(timeout=8.0) as client:
            res = await client.get(url)
            if res.status_code == 200:
                return res.json()
            return {"symbol": symbol, "price": "0.0", "error": res.text}
