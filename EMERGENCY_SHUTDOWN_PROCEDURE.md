# EMERGENCY SHUTDOWN PROCEDURE (KILL SWITCH)
**ALPHA TRADING 305 — AIFOS-V1**
**Document Classification:** EMERGENCY PROTOCOL — ALL OPERATORS

---

## 1. SUB-50MS MASTER KILL SWITCH ACTIVATION

In the event of an anomalous market event, broker disconnections, or system malfunction, the Master Kill Switch can be engaged immediately through 3 independent channels:

### Method A: Web UI Control Center (1 Click)
1. Open the Control Center at `https://alphatrading305.vercel.app/control-center` or local instance.
2. Click the red **Emergency Kill Switch** button in the header.
3. Confirm prompt. All active order routing is terminated immediately.

### Method B: API Endpoint (Direct HTTP)
```bash
curl -X POST "http://localhost:8000/api/v1/risk/kill-switch/activate" \
  -H "Content-Type: application/json" \
  -d '{"reason": "Manual operator emergency trigger", "actor": "operator"}'
```

### Method C: Local Server CLI Command
```bash
# Windows PowerShell
python -c "from core.risk.kill_switch import kill_switch; kill_switch.activate('Operator manual CLI emergency override'); print('KILL SWITCH ACTIVE')"

# Linux VPS
docker exec -t alpha305-api python -c "from core.risk.kill_switch import kill_switch; kill_switch.activate('CLI Override')"
```

---

## 2. IMMEDIATE POST-KILL-SWITCH ACTIONS

1. **Order Cancellation:** The risk engine broadcasts mass cancellation for all open pending orders.
2. **Position Flattening (Optional):** If configured, market orders are submitted to flatten open positions to cash.
3. **Database Audit Snapshot:** A forensic state snapshot is recorded into `audit_logs` with a unique tamper-evident SHA-256 signature.
4. **De-escalation:** The Kill Switch cannot be deactivated without operator re-authentication and explicit confirmation.
