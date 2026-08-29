"""Alpha Trading 305 - MetaTrader 5 Secure VPS Bridge & Node Management Router.

Endpoints:
- WebSocket /api/v1/mt5/bridge/ws: Authenticated outbound persistent tunnel for Windows Execution Nodes
- GET /api/v1/mt5/nodes: List registered nodes, connectivity states, and real-time telemetry
- POST /api/v1/mt5/nodes/register: Register a new Windows execution node and issue device token
- POST /api/v1/mt5/nodes/{device_id}/revoke: Revoke a node token
- POST /api/v1/mt5/nodes/{device_id}/probe: Send a test diagnostic ping to verify latency
"""

import json
import logging
import time
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from execution.brokers.platforms.mt5_bridge_hub import get_mt5_bridge_hub

logger = logging.getLogger("alpha.api.mt5_bridge")

router = APIRouter(prefix="/mt5", tags=["MetaTrader 5 Secure Bridge"])


class DeviceRegistrationRequest(BaseModel):
    device_id: str = Field(..., min_length=3, max_length=32, description="Permanent device identity, e.g. MT5-WIN-001")
    device_name: str = Field(default="Windows MT5 Execution Node", max_length=64)
    environment: str = Field(default="DEMO", description="DEMO | LIVE")


@router.get("/nodes")
async def list_mt5_nodes() -> List[Dict[str, Any]]:
    """List all registered Windows MT5 Execution Nodes and real-time telemetry."""
    hub = get_mt5_bridge_hub()
    return hub.list_nodes()


@router.get("/nodes/{device_id}")
async def get_mt5_node_status(device_id: str) -> Dict[str, Any]:
    """Fetch status, telemetry, and terminal connection state for a specific device."""
    hub = get_mt5_bridge_hub()
    node = hub.get_node(device_id)
    if not node:
        raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found")
    return node.to_dict()


@router.post("/nodes/register")
async def register_mt5_node(req: DeviceRegistrationRequest) -> Dict[str, Any]:
    """Register or re-issue token for a Windows Execution Node."""
    hub = get_mt5_bridge_hub()
    return hub.register_device(
        device_id=req.device_id,
        device_name=req.device_name,
        environment=req.environment,
    )


@router.post("/nodes/{device_id}/revoke")
async def revoke_mt5_node(device_id: str) -> Dict[str, Any]:
    """Revoke authorization for a Windows Execution Node."""
    hub = get_mt5_bridge_hub()
    revoked = hub.revoke_device(device_id)
    if not revoked:
        raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found")
    return {"status": "REVOKED", "device_id": device_id}


@router.post("/nodes/{device_id}/probe")
async def probe_mt5_node(device_id: str) -> Dict[str, Any]:
    """Send an active diagnostic probe to measure round-trip latency to the Windows node."""
    hub = get_mt5_bridge_hub()
    start = time.time()
    res = await hub.send_command(
        action="PING",
        payload={"timestamp": start},
        device_id=device_id,
        deadline_ms=3000,
    )
    latency = round((time.time() - start) * 1000.0, 2)
    return {
        "device_id": device_id,
        "success": res.get("success", False),
        "status": res.get("status", "STANDBY_OFFLINE"),
        "latency_ms": latency,
        "detail": res,
    }


@router.websocket("/bridge/ws")
async def mt5_bridge_websocket(
    websocket: WebSocket,
    device_id: str = Query(..., description="Device identity (e.g. MT5-WIN-001)"),
    token: str = Query(..., description="Authentication device token"),
):
    """Persistent authenticated WebSocket connection from the Windows MT5 Execution Node."""
    hub = get_mt5_bridge_hub()
    
    # 1. Authenticate device token
    if not hub.authenticate_device(device_id, token):
        logger.warning(f"Rejected unauthorized MT5 WebSocket connection from {device_id}")
        await websocket.close(code=4003, reason="Authentication failed")
        return

    # 2. Accept connection and register session
    await websocket.accept()
    session = await hub.register_connection(device_id, websocket)

    try:
        # 3. Message loop
        while True:
            raw_msg = await websocket.receive_text()
            try:
                msg = json.loads(raw_msg)
            except Exception:
                continue

            msg_type = msg.get("type", "")

            if msg_type == "HEARTBEAT":
                telemetry = msg.get("telemetry", {})
                hub.update_telemetry(device_id, telemetry)
                # Send heartbeat ACK
                await websocket.send_text(json.dumps({
                    "type": "HEARTBEAT_ACK",
                    "server_time": time.time(),
                }))

            elif msg_type == "COMMAND_RESPONSE":
                cmd_id = msg.get("command_id")
                result = msg.get("result", {})
                if cmd_id:
                    hub.handle_command_response(device_id, cmd_id, result)

            elif msg_type == "DISCONNECT_NOTICE":
                logger.info(f"Windows MT5 node {device_id} sent graceful disconnect notice.")
                break

    except WebSocketDisconnect:
        logger.info(f"Windows MT5 node {device_id} disconnected.")
    except Exception as e:
        logger.warning(f"Error in MT5 WebSocket tunnel for {device_id}: {e}")
    finally:
        hub.handle_disconnect(device_id)
