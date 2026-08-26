# INFRASTRUCTURE STRESS TEST CONFIGURATION
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Profile ID:** `INFRASTRUCTURE_STRESS_TEST`

---

## 1. PURPOSE & BOUNDARIES

The `INFRASTRUCTURE_STRESS_TEST` profile exists solely to stress-test server concurrency, task queue delays, database locks, WebSocket streaming, and UI table responsiveness under high order volumes.

### Parameter Configuration:
- **Simulated Capital:** **$10,000.00 USD**
- **Maximum Simultaneous Open Positions:** **8**
- **Maximum New Positions Per Day:** **24**
- **Candidate Submission Ceiling:** Up to **3 candidates** per engine per cycle.
- **Max Risk Per Trade:** **1.0% ($100.00 USD)**

---

## 2. METRIC ISOLATION INVARIANT

- **Separate Ledger:** All orders, fills, positions, and P&L from the stress-test environment are stored with `profile_type = 'INFRASTRUCTURE_STRESS_TEST'`.
- **Zero Blending:** Stress-test metrics are **never mixed** with the `CAPITAL_REALISTIC_400` portfolio metrics and cannot be cited as evidence for live trading readiness.
