# ALPHA TRADING 305 / AIFOS-V1
## Final Production Operations Runbook

---

### 1. Operations Overview & System Architecture

- **Linux Production VPS**: `40.160.86.156` (Sole Control Plane)
- **Windows Workstation**: `MT5-WIN-001` (Execution Worker Only)
- **Control Center URL**: `http://40.160.86.156`
- **Trading Mode**: `STANDBY_OFFLINE / SAFE` (Live real-money execution **NOT ACTIVATED**)

---

### 2. Onboarding Real Broker Accounts via Control Center

1. Open your browser and navigate to:
   **`http://40.160.86.156/trading/accounts`**
2. Click **Add Account**:
   - **MetaTrader 5**: Select `MetaTrader 5`, specify Broker Server Name (e.g. `ICMarkets-Live01`), select Node `MT5-WIN-001`, select Terminal Session (`MT5_SESSION_01`), and input Login and Password.
   - **Binance**: Select `Binance`, choose environment `LIVE` or `TESTNET`, input API Key and API Secret. (Ensure `Enable Withdrawals` is unchecked).
3. Click **Test Diagnostic**:
   - The backend runs an in-memory zero-trust diagnostic to verify server clock offset and API permissions.
   - Secrets are encrypted with AES-256-GCM and never logged or exposed in plaintext.

---

### 3. Account-Specific Live Activation Procedure

Real-money trading is OFF by default. To safely activate an individual account:

1. In the Control Center (`/trading/accounts`), locate the verified account card.
2. Click **Activate Live Execution**.
3. Verify that all Live Readiness Gates are marked green.
4. Input the exact confirmation phrase:
   ```
   I understand this account can execute real-money orders.
   ```
5. Enter your operator MFA token.
6. Click **Confirm Live Activation**.
7. The account status transitions to `LIVE_ACTIVE`. Only assigned agents may route orders through this account under Pre-Trade Risk Engine surveillance.

---

### 4. Emergency Procedures: Master Kill Switch

In any extreme volatility, unexpected behavior, or connectivity loss:
1. In the top navigation bar of the Control Center, click the red **EMERGENCY KILL SWITCH** button.
2. The Kill Switch transitions to `ACTIVE` globally across the entire cluster.
3. Every proposal is instantly vetoed with `RISK_REJECTED` and exactly **0 broker orders** are placed.
4. To resume operations after investigation, click **Deactivate Kill Switch** with operator authorization.
