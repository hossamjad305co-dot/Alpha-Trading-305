# CAPITAL REALISTIC 400 CONFIGURATION
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Profile ID:** `CAPITAL_REALISTIC_400`

---

## 1. AUTHORITATIVE PROFILE SPECIFICATION

This profile is the **only profile** whose historical paper performance may be evaluated to determine readiness for a future $400 real-money account.

### Parameter Invariants:
- **Simulated Initial Capital:** **$400.00 USD**
- **Maximum Risk Per Trade:** **0.25% ($1.00 USD)**
- **Maximum Simultaneous Open Positions:** **2**
- **Maximum New Positions Per Day:** **4**
- **Maximum Total Open Risk:** **0.50% ($2.00 USD)**
- **Maximum Correlated Group Risk:** **0.25% ($1.00 USD)**
- **Daily Loss Stop:** **1.0% ($4.00 USD)**
- **Weekly Loss Stop:** **3.0% ($12.00 USD)**
- **Maximum Drawdown Halt:** **8.0% ($32.00 USD)**

---

## 2. PROHIBITED STRATEGIES & INELIGIBLE INSTRUMENTS

- **Prohibitions:** Martingale, averaging down, unbounded grid trading, and position size doubling after loss are strictly prohibited and hard-blocked in code.
- **Ineligible Markets:** High-margin contract markets (`FUTURES`, `BONDS`, `CARBON_MARKETS`) with contract sizes exceeding $500 notional without fractional sizing are tagged:
  `INELIGIBLE_FOR_400_LIVE_CAPITAL`
  (These instruments remain active in simulation/research but cannot trigger orders in the $400 profile).
