# PAPER TRADING 90-DAY PROTOCOL
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Protocol Duration:** 90 Calendar Days

---

## 1. EVALUATION CRITERIA & ACCEPTANCE GATES

A strategy and market engine may be considered for live trading review only after completing **90 consecutive calendar days** of paper trading on the `CAPITAL_REALISTIC_400` profile while meeting all criteria:

1. **Representative Market Sample:** Minimum 30 completed paper trades per promoted strategy.
2. **Positive Net Expectancy:** Net edge $> 0$ after deducting real spreads, commissions, slippage, and AI spend.
3. **Zero Critical Risk Violations:** Zero daily loss breaches, zero duplicate orders, and zero trades outside market hours.
4. **Drawdown Control:** Maximum realized drawdown strictly $< 8.0\%$ ($32.00 USD).
5. **Restart Recovery:** Verified orderbook state and open positions restored without desynchronization across worker restarts.
6. **Staleness Immunity:** Zero orders executed on feeds older than 60 seconds.
