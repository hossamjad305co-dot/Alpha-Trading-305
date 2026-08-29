"""Alpha Trading 305 - VPS MT5 Bridge Hub & Device Registry.

Manages persistent, authenticated outbound WebSocket tunnels from Windows MT5 Execution Nodes:
- Device registry & token-based authentication (e.g. MT5-WIN-001)
- Bi-directional command dispatching (EXECUTE_ORDER, CLOSE_POSITION, MODIFY_ORDER, FETCH_ACCOUNT, etc.)
- Enforces command expiry deadlines, unique command IDs, and cryptographic signatures
- Collects real-time telemetry: CPU %, RAM MB, heartbeat latency, MT5 terminal status
- Guarantees fail-closed behavior: If Windows node or MT5 terminal is offline -> STANDBY_OFFLINE
"""

import asyncio
from datetime import datetime, timezone
import hashlib
import hmac
import json
import logging
import time
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, Field

logger = logging.getLogger("alpha.broker.mt5_bridge")


class MT5NodeTelemetry(BaseModel):
    """Real-time lightweight performance and terminal health telemetry from Windows node."""
    cpu_pct: float = 0.0
    ram_mb: float = 0.0
    latency_ms: float = 0.0
    mt5_terminal_connected: bool = False
    mt5_version: Optional[str] = None
    account_id: Optional[str] = None
    broker_server: Optional[str] = None
    currency: str = "USD"
    balance: float = 0.0
    equity: float = 0.0
    free_margin: float = 0.0
    margin: float = 0.0
    open_positions_count: int = 0
    pending_orders_count: int = 0
    environment: str = "DEMO"  # DEMO | LIVE


class MT5ExecutionCommand(BaseModel):
    """Secure command payload sent from Linux VPS to Windows Execution Node."""
    command_id: str = Field(default_factory=lambda: f"cmd-{uuid.uuid4().hex[:12]}")
    device_id: str
    account_id: str
    environment: str = "DEMO"  # DEMO | LIVE
    terminal_session_id: Optional[str] = None
    action: str  # OPEN_BUY | OPEN_SELL | CLOSE_POSITION | MODIFY_ORDER | CANCEL_ORDER | FETCH_STATUS | FLATTEN_ALL
    payload: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=time.time)
    deadline_ms: int = 5000  # Max validity window
    signature: Optional[str] = None


class MT5DeviceSession:
    """Active Windows Execution Node session state."""

    def __init__(
        self,
        device_id: str,
        device_name: str,
        auth_token: str,
        environment: str = "DEMO",
    ):
        self.device_id = device_id
        self.device_name = device_name
        self.auth_token = auth_token
        self.environment = environment.upper()
        self.websocket = None
        self.status = "OFFLINE"  # OFFLINE | CONNECTED | STANDBY_OFFLINE | AUTHENTICATION_FAILED
        self.telemetry = MT5NodeTelemetry(environment=self.environment)
        self.last_heartbeat: Optional[str] = None
        self.connected_at: Optional[str] = None
        self.pending_commands: Dict[str, asyncio.Future] = {}
        self.is_revoked: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "device_id": self.device_id,
            "device_name": self.device_name,
            "status": self.status,
            "environment": self.environment,
            "is_connected": self.websocket is not None and self.status in ["CONNECTED", "STANDBY_OFFLINE"],
            "mt5_terminal_connected": self.telemetry.mt5_terminal_connected,
            "account_id": self.telemetry.account_id,
            "broker_server": self.telemetry.broker_server,
            "latency_ms": self.telemetry.latency_ms,
            "cpu_pct": self.telemetry.cpu_pct,
            "ram_mb": self.telemetry.ram_mb,
            "balance": self.telemetry.balance,
            "equity": self.telemetry.equity,
            "open_positions_count": self.telemetry.open_positions_count,
            "last_heartbeat": self.last_heartbeat,
            "connected_at": self.connected_at,
        }


class MT5BridgeHub:
    """Master VPS coordinator for all Windows MT5 Execution Nodes."""

    def __init__(self):
        self._devices: Dict[str, MT5DeviceSession] = {}
        self._default_device_id: Optional[str] = None
        self._command_secret = "alpha_mt5_bridge_secret_305"
        self._init_default_node()

    def _init_default_node(self) -> None:
        """Initialize standard primary execution node identity MT5-WIN-001."""
        node_id = "MT5-WIN-001"
        token = hashlib.sha256(f"{node_id}:{self._command_secret}".encode()).hexdigest()[:32]
        session = MT5DeviceSession(
            device_id=node_id,
            device_name="Primary Windows MT5 Execution Node",
            auth_token=token,
            environment="DEMO",
        )
        self._devices[node_id] = session
        self._default_device_id = node_id

    def register_device(
        self, device_id: str, device_name: str, environment: str = "DEMO"
    ) -> Dict[str, Any]:
        """Register or re-issue credentials for a Windows Execution Node."""
        clean_id = device_id.strip().upper()
        token = hashlib.sha256(f"{clean_id}:{uuid.uuid4().hex}:{self._command_secret}".encode()).hexdigest()[:32]
        session = MT5DeviceSession(
            device_id=clean_id,
            device_name=device_name,
            auth_token=token,
            environment=environment.upper(),
        )
        self._devices[clean_id] = session
        logger.info(f"Registered Windows MT5 Execution Node: {clean_id} [{environment}]")
        return {"device_id": clean_id, "auth_token": token, "environment": environment.upper()}

    def revoke_device(self, device_id: str) -> bool:
        """Revoke device authorization immediately."""
        clean_id = device_id.strip().upper()
        if clean_id in self._devices:
            session = self._devices[clean_id]
            session.is_revoked = True
            session.status = "OFFLINE"
            session.websocket = None
            logger.warning(f"Revoked Windows MT5 Execution Node: {clean_id}")
            return True
        return False

    def authenticate_device(self, device_id: str, auth_token: str) -> bool:
        """Validate node token."""
        clean_id = device_id.strip().upper()
        session = self._devices.get(clean_id)
        if not session or session.is_revoked:
            return False
        return hmac.compare_digest(session.auth_token, auth_token)

    async def register_connection(self, device_id: str, websocket: Any) -> MT5DeviceSession:
        """Associate connected WebSocket with registered device session."""
        clean_id = device_id.strip().upper()
        session = self._devices.get(clean_id)
        if not session:
            raise ValueError(f"Unknown device ID: {clean_id}")

        session.websocket = websocket
        now_str = datetime.now(timezone.utc).isoformat()
        session.connected_at = now_str
        session.last_heartbeat = now_str
        session.status = "STANDBY_OFFLINE"  # Initial state until MT5 reports running
        logger.info(f"Windows MT5 Execution Node CONNECTED: {clean_id}")
        return session

    def handle_disconnect(self, device_id: str) -> None:
        """Handle node disconnect event."""
        clean_id = device_id.strip().upper()
        session = self._devices.get(clean_id)
        if session:
            session.websocket = None
            session.status = "OFFLINE"
            session.telemetry.mt5_terminal_connected = False
            # Cancel any pending command futures
            for cmd_id, fut in list(session.pending_commands.items()):
                if not fut.done():
                    fut.set_result({
                        "success": False,
                        "status": "CONTROL_CHANNEL_LOST",
                        "error": "Windows Execution Node disconnected during command execution.",
                    })
            session.pending_commands.clear()
            logger.warning(f"Windows MT5 Execution Node DISCONNECTED: {clean_id}")

    def update_telemetry(self, device_id: str, data: Dict[str, Any]) -> None:
        """Process heartbeat and telemetry payload from Windows node."""
        clean_id = device_id.strip().upper()
        session = self._devices.get(clean_id)
        if not session:
            return

        session.last_heartbeat = datetime.now(timezone.utc).isoformat()
        session.telemetry.cpu_pct = float(data.get("cpu_pct", 0.0))
        session.telemetry.ram_mb = float(data.get("ram_mb", 0.0))
        session.telemetry.latency_ms = float(data.get("latency_ms", 0.0))
        session.telemetry.mt5_terminal_connected = bool(data.get("mt5_terminal_connected", False))
        session.telemetry.mt5_version = data.get("mt5_version")
        session.telemetry.account_id = data.get("account_id")
        session.telemetry.broker_server = data.get("broker_server")
        session.telemetry.balance = float(data.get("balance", 0.0))
        session.telemetry.equity = float(data.get("equity", 0.0))
        session.telemetry.free_margin = float(data.get("free_margin", 0.0))
        session.telemetry.margin = float(data.get("margin", 0.0))
        session.telemetry.open_positions_count = int(data.get("open_positions_count", 0))
        session.telemetry.pending_orders_count = int(data.get("pending_orders_count", 0))
        session.telemetry.environment = data.get("environment", session.environment).upper()

        if session.telemetry.mt5_terminal_connected:
            session.status = "CONNECTED"
        else:
            session.status = "STANDBY_OFFLINE"

    def handle_command_response(self, device_id: str, command_id: str, result: Dict[str, Any]) -> None:
        """Receive command execution result from Windows node and resolve future."""
        clean_id = device_id.strip().upper()
        session = self._devices.get(clean_id)
        if session and command_id in session.pending_commands:
            fut = session.pending_commands.pop(command_id)
            if not fut.done():
                fut.set_result(result)

    async def send_command(
        self,
        action: str,
        payload: Dict[str, Any],
        device_id: Optional[str] = None,
        account_id: Optional[str] = None,
        environment: Optional[str] = None,
        terminal_session_id: Optional[str] = None,
        deadline_ms: int = 5000,
    ) -> Dict[str, Any]:
        """Dispatch signed execution command to Windows Execution Node with timeout & expiry."""
        target_id = (device_id or self._default_device_id or "MT5-WIN-001").strip().upper()
        session = self._devices.get(target_id)

        if not session or not session.websocket or session.status == "OFFLINE":
            logger.warning(f"Cannot dispatch command '{action}' to {target_id}: Node is OFFLINE.")
            return {
                "success": False,
                "status": "STANDBY_OFFLINE",
                "error": f"Windows MT5 Execution Node '{target_id}' is unreachable.",
            }

        cmd_id = f"cmd-{uuid.uuid4().hex[:12]}"
        now_ts = time.time()
        cmd_env = (environment or session.environment).upper()

        # Compute HMAC signature
        msg_sig_payload = f"{cmd_id}:{target_id}:{action}:{now_ts}"
        sig = hmac.new(session.auth_token.encode(), msg_sig_payload.encode(), hashlib.sha256).hexdigest()

        cmd = MT5ExecutionCommand(
            command_id=cmd_id,
            device_id=target_id,
            account_id=account_id or str(session.telemetry.account_id or "UNKNOWN"),
            environment=cmd_env,
            terminal_session_id=terminal_session_id,
            action=action,
            payload=payload,
            timestamp=now_ts,
            deadline_ms=deadline_ms,
            signature=sig,
        )

        loop = asyncio.get_running_loop()
        fut = loop.create_future()
        session.pending_commands[cmd_id] = fut

        try:
            # Send over WebSocket
            await session.websocket.send_text(json.dumps({
                "type": "EXECUTION_COMMAND",
                "command": cmd.model_dump(),
            }))

            # Await response with timeout
            timeout_sec = (deadline_ms / 1000.0) + 0.5
            result = await asyncio.wait_for(fut, timeout=timeout_sec)
            return result
        except asyncio.TimeoutError:
            session.pending_commands.pop(cmd_id, None)
            logger.error(f"Command '{action}' [{cmd_id}] timed out after {deadline_ms}ms on {target_id}")
            return {
                "success": False,
                "status": "COMMAND_EXPIRED",
                "error": f"Command '{action}' timed out waiting for Windows MT5 Node response.",
            }
        except Exception as e:
            session.pending_commands.pop(cmd_id, None)
            logger.error(f"Error sending command '{action}' to {target_id}: {e}")
            return {
                "success": False,
                "status": "ERROR",
                "error": str(e),
            }

    def get_node(self, device_id: Optional[str] = None) -> Optional[MT5DeviceSession]:
        target = (device_id or self._default_device_id or "MT5-WIN-001").strip().upper()
        return self._devices.get(target)

    def list_nodes(self) -> List[Dict[str, Any]]:
        return [s.to_dict() for s in self._devices.values()]


# Global MT5 Bridge Hub Singleton
_mt5_bridge_hub: Optional[MT5BridgeHub] = None


def get_mt5_bridge_hub() -> MT5BridgeHub:
    global _mt5_bridge_hub
    if _mt5_bridge_hub is None:
        _mt5_bridge_hub = MT5BridgeHub()
    return _mt5_bridge_hub
