# ALPHA TRADING 305 / AIFOS-V1
## Physical Windows MT5 Execution Worker Operations Runbook

---

### 1. Architectural Philosophy

The **Alpha Trading 305 / AIFOS-V1** execution architecture strictly enforces a physical division of responsibilities:

1. **Linux Production VPS (`40.160.86.156`)**:
   - Sole Control Plane.
   - Hosts all 166 Specialist Agents (`FX-MAC-001` through `PRT-DEV-166`).
   - Hosts Local LLM Inference Engine (`Ollama / Qwen 2.5 1.5B`).
   - Hosts Deterministic Pre-Trade Risk Engine & Master Emergency Kill Switch.
   - Hosts PostgreSQL 16, Redis 7, Next.js Control Center, and FastAPI Gateway.
   - Hosts `MT5BridgeHub`, `AccountRouter`, and `BrokerRouter`.

2. **Windows Workstation (`MT5-WIN-001`)**:
   - **Lightweight Execution Worker Only**.
   - Initiates an **OUTBOUND TLS WebSocket** connection (`wss://40.160.86.156/api/v1/mt5/bridge/ws`).
   - Requires **0 Inbound Firewall Ports** and **0 NAT Rules** on the home network.
   - Services multiple MT5 terminal sessions (`MT5_SESSION_01`, `MT5_SESSION_02`, `MT5_SESSION_03`).
   - **MUST NOT** run Ollama, Qwen, Agents, Strategies, Risk Engine, PostgreSQL, or Redis.
   - Validates cryptographic HMAC-SHA256 signatures, command deadlines ($\le 5000\text{ms}$), and terminal session bindings on every command.

---

### 2. Multi-Session Configuration on Windows

The Windows worker configuration is loaded from environment variables or `execution/windows_node/config.py`:

```powershell
# Environment Variables on Windows
$env:VPS_HOST = "40.160.86.156"
$env:MT5_DEVICE_ID = "MT5-WIN-001"
$env:MT5_DEVICE_TOKEN = "alpha_mt5_default_token_305"
$env:MT5_COMMAND_SECRET = "alpha_mt5_bridge_secret_305"
$env:MT5_ENVIRONMENT = "DEMO"  # Or LIVE when activated
```

#### Multi-Terminal Session Setup

When running multiple MT5 terminal instances on the same Windows PC:

| Session ID | Account Name | Broker / Server | Environment | Terminal Path |
|---|---|---|---|---|
| `MT5_SESSION_01` | ICMarkets Live #1 | `ICMarkets-Live01` | `LIVE` | `C:\Program Files\ICMarkets MT5\terminal64.exe` |
| `MT5_SESSION_02` | Pepperstone Live #2 | `Pepperstone-Live02` | `LIVE` | `C:\Program Files\Pepperstone MT5\terminal64.exe` |
| `MT5_SESSION_03` | MetaQuotes Demo #3 | `MetaQuotes-Demo` | `DEMO` | `C:\Program Files\MetaTrader 5\terminal64.exe` |

---

### 3. Launching the Windows Execution Node

To start the worker on the Windows workstation:

```powershell
# In PowerShell:
cd C:\Users\pc\.gemini\antigravity-ide\scratch\alpha-trading-305
.\execution\windows_node\start_node.ps1
```

Or execute via Python:
```powershell
& "C:\Users\pc\AppData\Local\Python\bin\python.exe" -m execution.windows_node.bridge_node
```

---

### 4. Telemetry, Health & Monitoring

The Windows worker transmits real-time telemetry every 5.0 seconds:
- **CPU Usage**: $< 0.5\%$ target
- **RAM Usage**: $< 60\text{ MB}$ target
- **MT5 Terminal Connection**: `CONNECTED` vs `STANDBY_OFFLINE`
- **Latency**: Round-trip WebSocket ping/pong in milliseconds

Monitor the live worker state in the Control Center at:
`http://40.160.86.156/control-center/mt5-nodes`

---

### 5. Emergency Procedures & Fail-Closed Invariant

1. **Terminal Disconnect**:
   If the native MetaTrader 5 terminal closes or loses broker connection, the node instantly reports `STANDBY_OFFLINE`. The Linux VPS immediately blocks any routing to that terminal session.

2. **Network Interruption**:
   If the outbound connection drops, the Windows worker enters an exponential backoff reconnect loop ($2\text{s}, 4\text{s}, 8\text{s}, \dots, 60\text{s}$). The Linux VPS marks the node `OFFLINE` and halts order dispatch.

3. **Master Kill Switch**:
   In any market emergency, clicking **Trip Kill Switch** in the Control Center halts all execution across all brokers and all nodes with **0 broker requests**.
