# ALPHA TRADING 305 / AIFOS-V1
## Multi-Account & Multi-Broker Routing Operations Runbook

---

### 1. Operations Overview

This runbook guides operators on managing multi-broker accounts, configuring isolated MT5 terminal sessions on `MT5-WIN-001`, assigning 166 specialist agents, and executing account-specific live activations safely.

---

### 2. Onboarding a New Broker Account

#### 2.1 via Control Center UI
1. Navigate to **Control Center** $\to$ **Trading Accounts** (`/trading/accounts`).
2. Click **Add Trading Account** (`+`).
3. Fill in the required fields:
   - **Account Label**: Human-readable identifier (e.g. `ICMarkets Live #1`).
   - **Broker Platform**: Select canonical broker (e.g. `MetaTrader 5`, `Binance`, `OANDA`).
   - **Environment Classification**: Choose `LIVE / REAL MONEY` or `DEMO / SANDBOX ONLY`.
   - **Execution Node**: Select `MT5-WIN-001` (for MT5/MT4).
   - **Terminal Session**: Select `MT5_SESSION_01`, `MT5_SESSION_02`, or `MT5_SESSION_03`.
   - **Broker Server Name**: Enter official server string (e.g. `ICMarkets-Live01`).
   - **Credentials**: Enter login and password (stored encrypted with AES-256-GCM).
4. Click **Save to Vault**.

#### 2.2 via REST API
```bash
curl -X POST http://40.160.86.156/api/v1/accounts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <OPERATOR_JWT>" \
  -d '{
    "account_name": "ICMarkets Live #1",
    "provider": "mt5",
    "environment": "LIVE",
    "account_type": "live",
    "currency": "USD",
    "server": "ICMarkets-Live01",
    "execution_node_id": "MT5-WIN-001",
    "terminal_session_id": "MT5_SESSION_01",
    "trading_permissions": ["FOREX", "CFD"],
    "credentials": {
      "login": "50123984",
      "password": "<SECRET>"
    }
  }'
```

---

### 3. Windows Node Multi-Account Configuration (`MT5-WIN-001`)

On the Windows workstation, update `execution/windows_node/config.py` or the environment variables:
```python
AUTHORIZED_ACCOUNTS = {
    "acc-3b89f192424f": {
        "server": "ICMarkets-Live01",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_01",
        "path": "C:\\Program Files\\ICMarkets MT5 1\\terminal64.exe"
    },
    "acc-16a1e60a9668": {
        "server": "Pepperstone-Live02",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_02",
        "path": "C:\\Program Files\\Pepperstone MT5 2\\terminal64.exe"
    },
    "acc-b8fbd53add6b": {
        "server": "MetaQuotes-Demo",
        "environment": "DEMO",
        "terminal_session_id": "MT5_SESSION_03",
        "path": "C:\\Program Files\\MetaTrader 5 Demo\\terminal64.exe"
    }
}
```

Run the multi-session node worker:
```powershell
python -m execution.windows_node.bridge_node
```

---

### 4. Assigning Specialist Agents to Accounts

1. In `/trading/accounts`, click **Configure Agents** on the target account card.
2. Select individual agent codes (e.g. `FX-MAC-001`, `FX-MAC-002`) or click **Select All 166**.
3. Click **Save Agent Assignments**.
4. The system validates that each agent's asset class matches the account permissions.

---

### 5. Live Activation Procedure (Strict 2-Step Gate)

An account in `LIVE_READY` or `CONNECTED` status is strictly **BLOCKED** from executing real-money trades until explicitly activated.

To activate:
1. In `/trading/accounts`, click **Activate Live** on the target account.
2. The modal displays:
   - Warning banner: `CAUTION: REAL MONEY EXECUTION ACTIVATION`.
   - Exact required confirmation phrase: `"I understand this account can execute real-money orders."`
   - Operator MFA 6-digit token input.
3. Upon submission:
   - Only the specified `account_id` transitions to `LIVE_ACTIVE`.
   - An immutable audit log entry is written to the audit log.
   - Sibling accounts remain in their prior state.

---

### 6. Emergency Procedures

#### 6.1 Trip Master Kill Switch
Immediately halts all order dispatch across all brokers and nodes:
```bash
curl -X POST http://40.160.86.156/api/v1/control/kill-switch/trip \
  -H "Authorization: Bearer <OPERATOR_JWT>" \
  -d '{"reason": "Emergency halt triggered by operator", "actor": "OPERATOR"}'
```

#### 6.2 Deactivate Individual Account
```bash
curl -X POST http://40.160.86.156/api/v1/accounts/<ACCOUNT_ID>/disable \
  -H "Authorization: Bearer <OPERATOR_JWT>"
```
