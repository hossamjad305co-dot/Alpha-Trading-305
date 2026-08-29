# ALPHA TRADING 305 / AIFOS-V1
## Phase 8 — Controlled Live Account Readiness Operations Runbook

---

### 1. Pre-Flight Checklist for Live Account Readiness

Before activating any live trading account:
1. **Pre-Trade Risk Limits Confirmed**: Verify max position size, max drawdown limit, and allowed asset classes in the Control Center.
2. **Master Emergency Kill Switch Confirmed**: Verify Kill Switch is in `DEACTIVATED / READY` state.
3. **Execution Worker Status**: If using MetaTrader 5, verify node `MT5-WIN-001` is connected and reporting `STANDBY_READY`.
4. **Exchange Security Settings**: If using Binance, verify `Enable Withdrawals` is disabled in your API settings.

---

### 2. Step-by-Step Live Account Activation Workflow

1. Open the Control Center: **`http://40.160.86.156/trading/accounts`**
2. Locate the target account card and click **Activate Live Execution**.
3. The UI validates the 11-point readiness criteria:
   - Account status is `LIVE_READY` or `READY_FOR_ACTIVATION`.
   - Account is enabled (`is_enabled: true`).
   - Master Kill Switch is not tripped.
   - Diagnostic tests have passed.
4. Enter the required confirmation phrase:
   ```
   I understand this account can execute real-money orders.
   ```
5. Provide your operator MFA token.
6. Click **Confirm Live Activation**.
7. The account transitions to `LIVE_ACTIVE`. The system begins deterministic order routing exclusively for assigned agents under active Pre-Trade Risk Engine monitoring.

---

### 3. Immediate Deactivation / Emergency Trip

If unexpected market events or latency anomalies occur:
- **Individual Account**: Click **Disable Account** on the account card in the Control Center.
- **Global Cluster**: Click the red **EMERGENCY KILL SWITCH** button in the header bar. All trading across all brokers and nodes is instantaneously vetoed with **0 broker requests**.
