# LIVE TRADING AUTHORIZATION CHECKLIST
**ALPHA TRADING 305 — AIFOS-V1**
**Document Classification:** RESTRICTED — OPERATOR CONSENT ONLY

---

## 1. MANDATORY OPERATOR PREREQUISITES

Before any future consideration of toggling `ENABLE_LIVE_EXECUTION = True`, the operator must independently verify and sign off on each prerequisite:

| # | Verification Item | Responsible Party | Operator Initial | Date |
| :-: | :--- | :--- | :---: | :---: |
| **1** | Continuous paper trading active for at least 30 consecutive calendar days without unhandled fatal crashes | Platform Lead | [ ] | |
| **2** | Maximum portfolio drawdown observed during validation remains below the 1.5% hard threshold | Quant & Risk Lead | [ ] | |
| **3** | All 10 pre-trade risk invariants tested with 0 bypasses | Risk Engineer | [ ] | |
| **4** | Real live broker account funded and API keys generated with restricted IP whitelisting | Broker Operator | [ ] | |
| **5** | All live broker API keys stored in AES-256-GCM encrypted vault with zero plaintext exposure | Security Officer | [ ] | |
| **6** | Sub-50ms Master Kill Switch verified and accessible via UI and CLI | DevOps Engineer | [ ] | |
| **7** | Applicable regional, financial, and tax compliance obligations reviewed | Legal Advisor | [ ] | |
| **8** | Explicit live capital ceiling and single-position size caps approved in writing | Fund Owner | [ ] | |

---

## 2. OPERATOR SIGNATURE & AUTHORIZATION STATEMENT

> "I hereby confirm that I have reviewed the technical, risk, security, and algorithmic performance data generated during the 30-day paper validation program. I understand the inherent risks of algorithmic trading and authorize the transition of Alpha Trading 305 into live execution under the bounded capital limits specified in `LIVE_CAPITAL_AND_RISK_LIMITS_TEMPLATE.md`."

* **Operator Full Name:** ___________________________
* **Signature:** ___________________________
* **Date & UTC Timestamp:** ___________________________
