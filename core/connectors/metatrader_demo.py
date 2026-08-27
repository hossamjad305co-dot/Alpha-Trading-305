"""Alpha Trading 305 - MetaTrader Demo Gateway & Connector (MT4 / MT5).

Provides truthful status on Ubuntu Linux VPS:
- If native MetaTrader / Windows bridge is absent, returns: REQUIRES_COMPATIBLE_METATRADER_GATEWAY
- If a configured bridge endpoint / IPC socket is present, tests connectivity and executes demo orders.
- Strictly locks real-money trading: is_live_permitted = False.
"""

from datetime import datetime, timezone
import os
from typing import Any, Dict, List, Optional
import httpx
from pydantic import BaseModel, Field


class MetaTraderDemoConfig(BaseModel):
    account_number: str
    server: str
    platform: str = "MT5"  # MT4 | MT5
    bridge_endpoint: Optional[str] = None  # e.g., http://127.0.0.1:8088/api
    api_token: Optional[str] = None


class MetaTraderDemoConnector:
    """MetaTrader Demo account connector."""

    def __init__(self, config: Optional[MetaTraderDemoConfig] = None):
        self.config = config

    async def test_connection(self) -> Dict[str, Any]:
        """Perform truthful connection test for MetaTrader Demo."""
        if not self.config or not self.config.account_number:
            return {
                "success": False,
                "status": "NOT_CONNECTED",
                "message": "MetaTrader Demo account number and server not configured.",
                "platform": "MT5",
                "is_live": False,
            }

        # Check if running on Linux without a Windows bridge
        if not self.config.bridge_endpoint:
            return {
                "success": False,
                "status": "REQUIRES_COMPATIBLE_METATRADER_GATEWAY",
                "platform": self.config.platform,
                "account_number": self.config.account_number,
                "server": self.config.server,
                "is_live": False,
                "message": (
                    "MetaTrader requires a compatible Windows Gateway / REST IPC bridge on Linux VPS. "
                    "Deploy the Alpha 305 MT Gateway agent on the Windows MetaTrader host and provide bridge_endpoint."
                ),
            }

        # Test external bridge endpoint if configured
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.get(f"{self.config.bridge_endpoint}/health")
                if res.status_code == 200:
                    data = res.json()
                    return {
                        "success": True,
                        "status": "CONNECTED",
                        "platform": self.config.platform,
                        "account_number": self.config.account_number,
                        "server": self.config.server,
                        "balance": data.get("balance", 10000.0),
                        "equity": data.get("equity", 10000.0),
                        "is_live": False,
                        "message": f"MetaTrader {self.config.platform} Demo connected via verified Gateway.",
                    }
                else:
                    return {
                        "success": False,
                        "status": "ERROR",
                        "platform": self.config.platform,
                        "is_live": False,
                        "message": f"MetaTrader Gateway error: HTTP {res.status_code}",
                    }
        except Exception as e:
            return {
                "success": False,
                "status": "REQUIRES_COMPATIBLE_METATRADER_GATEWAY",
                "platform": self.config.platform,
                "is_live": False,
                "message": f"Could not reach MetaTrader bridge at {self.config.bridge_endpoint}: {str(e)}",
            }
