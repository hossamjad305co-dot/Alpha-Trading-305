# LIVE CAPITAL & RISK LIMITS TEMPLATE
**ALPHA TRADING 305 — AIFOS-V1**
**Document Purpose:** Parameterized institutional capital and risk caps for live execution.

---

## 1. DEFAULT CONSERVATIVE CAPITAL ALLOCATION (TIER 1 LIVE)

* **Maximum Total Live Capital Allocated:** **$5,000.00 USD** (Initial live micro-pilot)
* **Maximum Daily Loss Limit (Hard Cutoff):** **$100.00 USD (2.0% of Live Capital)**
* **Maximum Total Drawdown Breaker:** **$250.00 USD (5.0% of Live Capital)**
* **Maximum Single-Trade Risk:** **$25.00 USD (0.5% of Live Capital)**
* **Maximum Concurrent Open Positions:** **3 Positions**
* **Maximum Gross Leverage:** **1.0x (No margin leverage in initial live tier)**

---

## 2. ASSET CLASS EXPOSURE CEILINGS

| Asset Class | Maximum Portfolio Allocation (%) | Maximum Capital Cap ($) | Approved Timeframes | Permitted Instruments |
| :--- | :---: | :---: | :---: | :--- |
| **Forex Majors** | 50.0% | $2,500.00 | 1H, 4H, 1D | `EUR/USD`, `GBP/USD`, `USD/JPY` |
| **Equities & ETFs** | 30.0% | $1,500.00 | 1H, 1D | `SPY`, `AAPL`, `MSFT` |
| **Crypto (Spot Only)**| 20.0% | $1,000.00 | 1H, 4H | `BTC/USDT`, `ETH/USDT` |
| **Derivatives / Futures**| 0.0% | $0.00 | N/A | **LOCKED (Zero Allocation)** |

---

## 3. SLIPPAGE & EXECUTION SPEED CONSTRAINTS

* **Forex Maximum Permissible Slippage:** **2.0 bps (0.02%)**
* **Crypto Maximum Permissible Slippage:** **5.0 bps (0.05%)**
* **Equities Maximum Permissible Slippage:** **1.5 bps (0.015%)**
* **Round-Trip Execution Latency Cutoff:** **150ms** (Orders exceeding 150ms are aborted)
