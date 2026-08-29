"""Alpha Trading 305 - Canonical Multi-Broker & Multi-Account Execution Command Contract.

Defines the authoritative execution command structure dispatched from the Linux Control Plane
to Execution Adapters and Execution Nodes (such as MT5-WIN-001).
"""

from datetime import datetime, timezone
from enum import Enum
import hashlib
import hmac
import time
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, Field


class ExecutionAction(str, Enum):
    OPEN_BUY = "OPEN_BUY"
    OPEN_SELL = "OPEN_SELL"
    CLOSE_POSITION = "CLOSE_POSITION"
    MODIFY_SL_TP = "MODIFY_SL_TP"
    CANCEL_ORDER = "CANCEL_ORDER"
    PROBE_HEALTH = "PROBE_HEALTH"
    SYNC_STATE = "SYNC_STATE"


class ExecutionOrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    TAKE_PROFIT = "TAKE_PROFIT"


class ExecutionCommandContract(BaseModel):
    """Authoritative Execution Command Contract."""

    command_id: str = Field(default_factory=lambda: f"cmd-{uuid.uuid4().hex[:12]}", description="Unique command UUID")
    broker_id: str = Field(..., description="Target broker identifier (e.g. MT5, BINANCE, OANDA)")
    account_id: str = Field(..., description="Authoritative target trading account identifier (e.g. ACC-MT5-001)")
    environment: str = Field(..., description="DEMO | SANDBOX | LIVE")
    execution_node_id: Optional[str] = Field(default=None, description="Target execution node ID (e.g. MT5-WIN-001)")
    terminal_session_id: Optional[str] = Field(default=None, description="Target terminal/session ID (e.g. MT5_SESSION_01)")
    action: ExecutionAction = Field(default=ExecutionAction.OPEN_BUY, description="Execution action")
    
    # Order parameters
    symbol: str = Field(..., description="Target instrument symbol (e.g. EURUSD, BTCUSDT)")
    side: str = Field(..., description="BUY | SELL")
    quantity: float = Field(..., gt=0.0, description="Order quantity / lot size")
    order_type: ExecutionOrderType = Field(default=ExecutionOrderType.MARKET, description="MARKET | LIMIT")
    price: Optional[float] = Field(default=None, description="Execution/limit price")
    stop_loss: Optional[float] = Field(default=None, description="Stop loss price")
    take_profit: Optional[float] = Field(default=None, description="Take profit price")
    
    # Context & Security
    agent_code: Optional[str] = Field(default=None, description="Requesting agent code (e.g. FX-MAC-001)")
    strategy_id: Optional[str] = Field(default=None, description="Requesting strategy ID")
    timestamp: float = Field(default_factory=time.time, description="Unix timestamp (seconds)")
    deadline_ms: int = Field(default=5000, ge=500, le=30000, description="Command validity window in milliseconds")
    signature: str = Field(default="", description="HMAC-SHA256 signature generated with shared command secret")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary audit metadata")

    def generate_signature(self, secret: str) -> str:
        """Generate HMAC-SHA256 signature for this command contract."""
        payload = f"{self.command_id}:{self.broker_id}:{self.account_id}:{self.environment}:{self.execution_node_id}:{self.terminal_session_id}:{self.action.value}:{self.symbol}:{self.quantity}:{self.timestamp}"
        return hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()

    def verify_signature(self, secret: str) -> bool:
        """Verify the cryptographic HMAC-SHA256 signature."""
        if not self.signature:
            return False
        expected = self.generate_signature(secret)
        return hmac.compare_digest(self.signature, expected)

    def is_expired(self) -> bool:
        """Check if command has exceeded its deadline."""
        now = time.time()
        elapsed_ms = (now - self.timestamp) * 1000.0
        return elapsed_ms > self.deadline_ms
