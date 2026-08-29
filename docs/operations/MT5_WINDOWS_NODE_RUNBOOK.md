# ALPHA TRADING 305 / AIFOS-V1
## MT5 Windows Execution Node Operations & Setup Runbook

---

### 1. Node Identity & System Role

- **Node Identity**: `MT5-WIN-001`
- **Machine Type**: Local Windows Workstation
- **Role**: **Execution Worker Only**
- **Connected Linux VPS**: `40.160.86.156` (Outbound persistent TLS WebSocket)
- **Target Invariant**: Windows worker **NEVER** runs strategies, 166 agents, Ollama/Qwen LLM, Risk Engine, PostgreSQL, or Redis.

---

### 2. Multi-Terminal Session Configuration

Node `MT5-WIN-001` can service multiple isolated MT5 desktop terminals concurrently:

```json
{
  "device_id": "MT5-WIN-001",
  "authorized_accounts": {
    "acc-mt5-live-01": {
      "server": "ICMarkets-Live01",
      "environment": "LIVE",
      "terminal_session_id": "MT5_SESSION_01"
    },
    "acc-mt5-live-02": {
      "server": "Pepperstone-Live02",
      "environment": "LIVE",
      "terminal_session_id": "MT5_SESSION_02"
    },
    "acc-mt5-demo-03": {
      "server": "MetaQuotes-Demo",
      "environment": "DEMO",
      "terminal_session_id": "MT5_SESSION_03"
    }
  }
}
```

---

### 3. Quickstart Launcher

1. Launch via PowerShell script:
```powershell
cd C:\Users\pc\.gemini\antigravity-ide\scratch\alpha-trading-305
.\execution\windows_node\start_node.ps1
```

2. Or launch via Batch launcher:
```cmd
execution\windows_node\start_node.bat
```

3. Telemetry and terminal status are automatically reported to the Control Center at `http://40.160.86.156/control-center/mt5-nodes` every 5 seconds.
