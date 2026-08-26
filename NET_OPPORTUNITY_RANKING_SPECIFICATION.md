# NET OPPORTUNITY RANKING SPECIFICATION
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Module:** `core/portfolio/net_edge_ranker.py`

---

## 1. MATHEMATICAL FORMULATION

The platform optimizes expected **NET PROFIT AFTER ALL COSTS**. An opportunity is ranked and submitted to the deterministic risk manager according to:

$$\text{Expected Net Edge} = \text{Expected Gross P\&L} - \sum \text{Friction Costs}$$

Where:
$$\text{Expected Gross P\&L} = (\text{Gross Win P\&L} \times P_{\text{win}}) - (\text{Gross Loss P\&L} \times (1 - P_{\text{win}}))$$

$$\sum \text{Friction Costs} = C_{\text{spread}} + C_{\text{comm}} + C_{\text{slip}} + C_{\text{funding}} + C_{\text{borrow}} + C_{\text{reg}} + C_{\text{AI}} + C_{\text{infra}}$$

---

## 2. REJECTION RULES & SAFETY GATES

A candidate opportunity is **automatically rejected** prior to risk submission if:
1. **Net Edge $\le 0$:** Negative expected return after conservative costs.
2. **Reward-to-Risk $< 1.3$:** Fails minimum risk-reward threshold.
3. **Cost-to-Risk Ratio $> 25\%$:** Friction consumes excessive risk budget.
4. **Data Quality Score $< 70$:** Data timestamp $> 60$ seconds old or abnormal spread detected.
5. **Portfolio Correlation $> 0.70$:** Exceeds maximum correlated asset exposure.
6. **Market Closed:** Trading during non-session hours or exchange holidays.

---

## 3. MULTI-ENGINE POOL & RANKING POLICY

- **Engine Candidate Ceiling:** Up to **3 candidates** per engine per analysis cycle.
- **Cross-Engine Ranking:** All approved candidates are ranked globally by Net Edge descending, then Reward-to-Risk descending.
- **Central Portfolio Execution:** Only the top $N$ ranked candidates fitting the active portfolio risk cap (e.g. 2 for `$400` capital profile) proceed to execution.
