"""Alpha Trading 305 - Windows MT5 Execution Node Configuration.

Loads environment variables or local settings for the Windows execution service:
- VPS_WS_URL: Secure WebSocket endpoint on production VPS (e.g. wss://40.160.86.156/api/v1/mt5/bridge/ws)
- DEVICE_ID: Unique node identity (default: MT5-WIN-001)
- DEVICE_TOKEN: Authenticated registration token matching MT5BridgeHub
- HEARTBEAT_INTERVAL_SEC: Periodic telemetry heartbeat frequency (default: 5s)
"""

import os
from typing import Optional
from pydantic import BaseModel, Field


class WindowsNodeConfig(BaseModel):
    vps_host: str = Field(default_factory=lambda: os.getenv("VPS_HOST", "40.160.86.156"))
    vps_ws_url: Optional[str] = Field(default_factory=lambda: os.getenv("VPS_WS_URL"))
    device_id: str = Field(default_factory=lambda: os.getenv("MT5_DEVICE_ID", "MT5-WIN-001"))
    device_token: str = Field(default_factory=lambda: os.getenv("MT5_DEVICE_TOKEN", "alpha_mt5_default_token_305"))
    heartbeat_interval_sec: float = Field(default=5.0)
    command_secret: str = Field(default_factory=lambda: os.getenv("MT5_COMMAND_SECRET", "alpha_mt5_bridge_secret_305"))
    environment: str = Field(default_factory=lambda: os.getenv("MT5_ENVIRONMENT", "DEMO"))  # DEMO | LIVE
    authorized_accounts: dict = Field(default_factory=dict)  # account_id -> {server, environment, terminal_session_id}

    def get_ws_endpoint(self) -> str:
        if self.vps_ws_url:
            return f"{self.vps_ws_url}?device_id={self.device_id}&token={self.device_token}"
        
        protocol = "wss" if not self.vps_host.startswith("localhost") and not self.vps_host.startswith("127.0.0.1") else "ws"
        port_suffix = ":8000" if self.vps_host in ["localhost", "127.0.0.1"] else ""
        return f"{protocol}://{self.vps_host}{port_suffix}/api/v1/mt5/bridge/ws?device_id={self.device_id}&token={self.device_token}"


# Global configuration instance
node_config = WindowsNodeConfig()


def get_node_config() -> WindowsNodeConfig:
    return node_config
