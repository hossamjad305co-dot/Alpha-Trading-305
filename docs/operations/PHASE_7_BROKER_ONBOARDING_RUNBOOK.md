# ALPHA TRADING 305 / AIFOS-V1
## Phase 7 — Controlled Broker Onboarding & Safe Diagnostics Runbook

---

### 1. Controlled DEMO Onboarding Procedure

To safely onboard a DEMO or paper trading account without financial risk:

1. Open your browser and navigate to:
   **`http://40.160.86.156/trading/accounts`**
2. Click **Add Account**.
3. Fill in the DEMO account parameters:
   - **Account Name**: e.g. `MetaQuotes Demo Session 03`
   - **Broker / Platform**: Select `MetaTrader 5`
   - **Environment**: Select `DEMO / SANDBOX` (displayed in blue)
   - **Server**: e.g. `MetaQuotes-Demo`
   - **Execution Node**: Select `MT5-WIN-001`
   - **Terminal Session**: Select `MT5_SESSION_03`
   - **Credentials**: Input your MT5 Demo Login and Password
4. Click **Save Account**. The credentials are encrypted with AES-256-GCM in the vault.
5. Click **Test Diagnostic**:
   - The diagnostic tests the connection in memory and updates the account card.
   - Zero orders or market modifications are executed.

---

### 2. Binance Safe Read-Only Diagnostic Procedure

1. In the Control Center (`/trading/accounts`), click **Add Account** $\to$ Select `Binance`.
2. Select Environment: `TESTNET` (for paper testing) or `LIVE`.
3. Input API Key and API Secret.
   > [!IMPORTANT]
   > **Ensure that "Enable Withdrawals" is UNCHECKED** in your Binance API key management console.
4. Click **Test Diagnostic**:
   - The backend runs a server time offset check and SAPI restriction check (`/sapi/v1/account/apiRestrictions`).
   - If `Enable Withdrawals` is detected as `True`, the system issues a prominent `SECURITY_WARNING` and blocks automated live trading until withdrawals are disabled.

---

### 3. MT5 Multi-Session Routing Rules

When configuring multiple MT5 instances on the Windows workstation `MT5-WIN-001`:
1. Launch each terminal with its dedicated data directory if running concurrently.
2. Bind each account to its specific session ID (`MT5_SESSION_01`, `MT5_SESSION_02`, `MT5_SESSION_03`).
3. If an agent attempts to route an order targeting Session 01 to Session 02, the Windows worker automatically vetoes the execution with `TERMINAL_SESSION_MISMATCH` with **0 broker calls**.
