# CONTROL PLATFORM REDESIGN SPECIFICATION
**ALPHA TRADING 305 — AIFOS-V1**
**Specification Version:** 2.0-DYNAMIC | **Classification:** INSTITUTIONAL ARCHITECTURE

---

## 1. COMPREHENSIVE INFORMATION ARCHITECTURE

The redesigned frontend architecture is partitioned into 9 dedicated operational domains:

```
apps/dashboard/app/
├── overview/
│   └── page.tsx              # System health, Mode HUD, Telemetry, Quick Actions
├── trading/
│   └── page.tsx              # Paper Trading Engine, Orders, Positions, Strategies, Risk, Kill Switch
├── markets/
│   └── page.tsx              # Markets, Symbols/Watchlists, Data Feeds, News/Sentiment, Field Mapping
├── ai-lab/
│   └── page.tsx              # AI Providers (+Add), Models (+Add), Workflows (+Create), Cost Analytics
├── integrations/
│   └── page.tsx              # Brokers (+Add), Webhooks, Developer Tools, Generic Dynamic Connectors
├── infrastructure/
│   └── page.tsx              # Servers (+Add VPS), Endpoints, Docker Services, Backups, Safe Actions
├── security/
│   └── page.tsx              # Users, Roles (RBAC), MFA/TOTP, Key Vault, Sessions, Cryptographic Audit
├── reports/
│   └── page.tsx              # Paper Reports, AI Evaluations, Validation Milestones, Incident Ledger
└── settings/
    └── page.tsx              # Preferences, Language (AR/EN), Layout Customizer, First-Run Wizard
```

---

## 2. PERSISTENT TOP STATUS BAR SPECIFICATION

Every page renders a persistent status header with sub-second reactive updates:
* **Operating Mode:** `[PAPER MODE]` (Green/Cyan) or `[LIVE MODE]` (Red, requiring operator multi-sig).
* **Backend Health:** `FastAPI v1.0.0 (ONLINE - 200 OK)`
* **Worker Status:** `Continuous Ingestion Active (Cycle #142)`
* **Data Freshness:** `0.8s ago (FRESH)`
* **Broker Status:** `Alpaca Paper / Binance Testnet (CONNECTED)`
* **Risk Engine:** `Deterministic Pre-Trade Gate: 10/10 Invariants Enforced`
* **AI Daily Spend:** `$0.042 / $25.00 (0.17% Budget Utilized)`
* **Emergency Kill Switch Button:** Always accessible in 1 click.

---

## 3. UNIFIED CRUD & FORM LIFECYCLE PATTERN

All management pages adhere to a standardized, deterministic lifecycle pattern:
1. **Search, Filter & Sort:** Instant client/server filtering by category, status, and search tokens.
2. **Action Modals & Drawers:** High-visibility primary action button (`+ Add ...`) launching an accessible modal with step-by-step validation.
3. **In-UI Connection Testing:** Operators can click `[Test Connection]` to verify credentials and endpoint latency before persisting.
4. **Optimistic Updates & Backend Persistence:** Mutations are validated via Pydantic on the FastAPI backend, written to SQLite/PostgreSQL with automatic timestamping and SHA-256 audit log chaining.
5. **Confirmation Guards:** Destructive actions (`Delete`, `Disable`, `Restart`, `Kill Switch`) require step-up confirmation modals.
