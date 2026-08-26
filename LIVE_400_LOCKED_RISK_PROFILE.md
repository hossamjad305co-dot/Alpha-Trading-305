# LIVE 400 LOCKED RISK PROFILE
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **State:** `LIVE_400_LOCKED` (Hard Locked)

---

## 1. INVARIANT & ACTIVATION LOCKOUT

- **Safety Gate:** `ENABLE_LIVE_EXECUTION = False` strictly enforced in settings, database, and container environments.
- **Activation Prerequisite:** Unlocking requires:
  1. Successful completion of the 90-day paper validation protocol.
  2. Manual operator inspection of forensic audit reports.
  3. Adding verified broker live API keys with **withdrawal permissions explicitly disabled**.
  4. Setting strict IP allowlisting on broker accounts.
  5. Multi-signature TOTP authentication confirmation.

---

## 2. LIVE TRADING RISK CONSTRAINTS (WHEN UNLOCKED)

- **Initial Real Capital:** **$400.00 USD**
- **Starting Risk Per Trade:** **0.10% ($0.40 USD)**
- **Maximum Risk Per Trade:** **0.25% ($1.00 USD)**
- **Maximum Simultaneous Open Positions:** **2**
- **Maximum New Positions Per Day:** **4**
- **Daily Loss Stop:** **1.0% ($4.00 USD)**
- **Weekly Loss Stop:** **3.0% ($12.00 USD)**
- **Maximum Drawdown Halt:** **8.0% ($32.00 USD)**
- **Leverage:** Restricted to 1:1 spot or strictly defined risk options spreads.
