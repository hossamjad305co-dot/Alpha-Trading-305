# ALPHA TRADING 305 / AIFOS-V1
# OPERATIONS RUNBOOK: WINDOWS MT5 EXECUTION NODE

---

## 1. PREREQUISITES & SYSTEM REQUIREMENTS

- **Operating System**: Windows 10 / Windows 11 / Windows Server 2019+ (64-bit)
- **Python**: Python 3.10 to 3.12+ (64-bit)
- **MetaTrader 5**: Official desktop terminal installed and logged into target broker account
- **Network**: Internet access with outbound HTTPS / WSS connectivity to `40.160.86.156` (Port 443/80)
- **Inbound Ports**: NONE required. (Zero firewall/router port forwarding needed)

---

## 2. INSTALLATION & SETUP

### Step 1: Install Python Dependencies
Open PowerShell or Command Prompt on the Windows machine and run:
```cmd
pip install websockets psutil
```
*(Optional: `pip install MetaTrader5` for official terminal IPC)*

### Step 2: Configure Environment (Optional)
By default, the worker connects to `40.160.86.156` with device ID `MT5-WIN-001`. If custom credentials or tokens are needed, set environment variables:
```cmd
set VPS_HOST=40.160.86.156
set MT5_DEVICE_ID=MT5-WIN-001
set MT5_DEVICE_TOKEN=alpha_mt5_default_token_305
set MT5_ENVIRONMENT=DEMO
```

### Step 3: Launch MetaTrader 5 Terminal
1. Open your MetaTrader 5 desktop client.
2. In MT5, navigate to **Tools $\to$ Options $\to$ Expert Advisors**.
3. Check: **"Allow algorithmic trading"**.
4. Log into your designated broker account.

### Step 4: Start the Execution Worker
Run the launcher script:
```cmd
execution\windows_node\start_node.bat
```
Or via PowerShell:
```powershell
.\execution\windows_node\start_node.ps1
```

---

## 3. VERIFYING CONNECTION IN CONTROL CENTER

1. Open your browser and navigate to:
   `https://40.160.86.156/control-center/mt5-nodes`
2. Confirm the status card for `MT5-WIN-001`:
   - **Status**: `CONNECTED`
   - **MT5 Terminal**: `RUNNING`
   - **Heartbeat**: `HEALTHY` (latency typically 15–40 ms)
   - **Resource Usage**: `CPU: ~0.2%`, `RAM: ~48 MB`
   - **Execution**: `READY`

---

## 4. TROUBLESHOOTING & FAILURE STATES

| Failure Symptom | Probable Cause | Action |
| :--- | :--- | :--- |
| `STANDBY_OFFLINE` | MT5 Terminal is closed or "Allow algorithmic trading" is disabled | Open MT5 terminal, ensure logged into broker, check Algorithmic Trading icon |
| `OFFLINE` | Windows daemon process is stopped or VPS disconnected | Check `start_node.bat` console log, restart script |
| `AUTHENTICATION_FAILED` | Device token mismatch between VPS and Windows node | Register/re-issue device token via `/control-center/mt5-nodes` |
| `COMMAND_EXPIRED` | High network latency or clock desynchronization | Sync Windows time via Windows Settings $\to$ Date & Time $\to$ Sync Now |
| `COMMAND_REJECTED` | Proposal vetoed by Linux Pre-Trade Risk Engine | Check Risk Engine logs on VPS; command never reaches MT5 |
