# ALPHA TRADING 305 / AIFOS-V1
# ARCHITECTURE: WINDOWS MT5 EXECUTION NODE & SECURE VPS BRIDGE

---

## 1. SYSTEM OVERVIEW & CORE OBJECTIVES

Alpha Trading 305 / AIFOS-V1 is an institutional quantitative trading platform deployed across a hybrid topology:
1. **Linux Production VPS (`40.160.86.156`)**: The authoritative Control Plane and Research Hub. Runs PostgreSQL, Redis, Nginx, FastAPI, Next.js Dashboard, 166 Deterministic AI Agents, Local Ollama/Qwen 2.5 LLM, Deterministic Pre-Trade Risk Engine, Master Kill Switch, and the AES-256-GCM Credential Vault.
2. **Windows MT5 Execution Node (`MT5-WIN-001`)**: A lightweight worker daemon running on a local Windows workstation. Its sole responsibility is to interface with the native MetaTrader 5 desktop terminal, receive risk-approved execution commands from the Linux VPS, execute them against MetaTrader 5, and stream truthful account, order, and position telemetry back to the VPS.

```
                                 LINUX PRODUCTION VPS (40.160.86.156)
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                             │
│   166 Agent Swarm ──► Strategies ──► Local LLM (Qwen 2.5)                                    │
│                                                │                                            │
│                                                ▼                                            │
│                                 Deterministic Pre-Trade Risk Engine                         │
│                                 & Sub-50ms Master Kill Switch                               │
│                                                │                                            │
│                                        [ Risk APPROVED ]                                    │
│                                                ▼                                            │
│                                    Broker Gateway & Registry                                │
│                                                │                                            │
│                                                ▼                                            │
│                                    MetaTrader5BrokerAdapter                                 │
│                                                │                                            │
│                                                ▼                                            │
│                               MT5BridgeHub / DeviceRegistry                                 │
│                                  (/ws/v1/mt5-bridge)                                        │
│                                                │                                            │
└────────────────────────────────────────────────┼────────────────────────────────────────────┘
                                                 │
                                                 │ Authenticated Outbound WebSocket / TLS
                                                 │ (Device Token + HMAC-SHA256 Signature)
                                                 │ [ZERO INBOUND PORTS ON WINDOWS ROUTER]
                                                 ▼
                                  WINDOWS PC EXECUTION NODE (MT5-WIN-001)
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                             │
│   Windows MT5 Bridge Service (execution/windows_node/)                                      │
│     ├── Authenticated WS Client (auto-reconnect, heartbeat 5s, latency measurement)         │
│     ├── Command Security Guard (expiry check, deduplication cache, auth verification)       │
│     ├── Telemetry & State Monitor (CPU 0.2%, RAM <60MB, MT5 terminal status)                │
│     └── MT5 Terminal Connector                                                              │
│           │                                                                                 │
│           ▼ (IPC / official MetaTrader5 Python API)                                         │
│   MetaTrader 5 Client Terminal                                                              │
│     ├── Real-time Account / Balance / Equity Sync                                           │
│     ├── Position & Pending Order Tracking                                                   │
│     └── Direct Broker Execution (BUY/SELL/MODIFY/CLOSE)                                     │
│                                                                                             │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. NON-NEGOTIABLE ARCHITECTURAL INVARIANTS

1. **Strict Execution Worker Separation**:
   - The Windows Execution Node does **NOT** run AI agents, Ollama/Qwen LLMs, strategies, risk engines, PostgreSQL, or Redis.
   - The Windows node **NEVER** generates trade proposals independently.
2. **Authoritative Control Flow**:
   $$\text{Agent} \to \text{Strategy} \to \text{Local LLM} \to \text{Pre-Trade Risk Engine} \to \text{Live Readiness Gate} \to \text{Broker Gateway} \to \text{MT5 Bridge} \to \text{Windows Node} \to \text{MT5}$$
3. **Zero Inbound Port Exposure on Windows**:
   - The Windows daemon establishes an **outbound** persistent TLS WebSocket connection (`wss://40.160.86.156/api/v1/mt5/bridge/ws`).
   - No NAT port forwarding, no router firewall changes, and no public port 5555 listeners are required on the Windows host.
4. **Deterministic Fail-Closed Behavior**:
   - If the VPS disconnects $\to$ `NEW_EXECUTION = BLOCKED`.
   - If MT5 terminal is closed $\to$ `STANDBY_OFFLINE` (execution blocked, 0 orders placed).
   - If Master Kill Switch trips $\to$ `BLOCKED` (all new execution halts immediately).
5. **Command Security**:
   - Every command payload contains: `command_id` (UUID), `timestamp`, `deadline_ms` (max 5000ms), `device_id`, `account_id`, `action`, `payload`, and `signature` (HMAC-SHA256).
   - Stale, expired, duplicate, or tampered commands are rejected immediately.
6. **Resource Footprint**:
   - Idle RAM usage $< 60\text{ MB}$, Idle CPU $< 0.5\%$.

---

## 3. DATA & PROTOCOL SCHEMAS

### 3.1 Command Protocol Schema
```json
{
  "type": "EXECUTION_COMMAND",
  "command": {
    "command_id": "cmd-8f3e2a1b9c4d",
    "device_id": "MT5-WIN-001",
    "account_id": "50012345",
    "action": "OPEN_BUY",
    "payload": {
      "symbol": "EURUSD",
      "quantity": 0.10,
      "order_type": "MARKET",
      "price": 1.0854,
      "stop_loss": 1.0810,
      "take_profit": 1.0920,
      "environment": "DEMO"
    },
    "timestamp": 1756483200.123,
    "deadline_ms": 5000,
    "signature": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  }
}
```

### 3.2 Telemetry & Heartbeat Schema
```json
{
  "type": "HEARTBEAT",
  "telemetry": {
    "cpu_pct": 0.2,
    "ram_mb": 47.8,
    "latency_ms": 24.5,
    "mt5_terminal_connected": true,
    "mt5_version": "5.0.38",
    "account_id": "50012345",
    "broker_server": "ICMarkets-Live",
    "currency": "USD",
    "balance": 25000.0,
    "equity": 25150.0,
    "free_margin": 24800.0,
    "margin": 350.0,
    "open_positions_count": 1,
    "pending_orders_count": 0,
    "environment": "LIVE"
  }
}
```
