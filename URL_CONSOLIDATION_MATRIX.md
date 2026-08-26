# URL CONSOLIDATION MATRIX
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Canonical Origin:** `https://alphatrading305.com`

---

## 1. CANONICAL ROUTES MAPPING

All platform functionality is consolidated under **one canonical website** with unified authentication:

| Canonical Route | Interface Purpose | Backend API Endpoint |
| :--- | :--- | :--- |
| `/login` | Operator MFA Login & Session Init | `POST /api/v1/auth/login` |
| `/overview` | Real-time Operations & Paper P&L | `GET /api/v1/control/summary` |
| `/trading` | Dual Profile Paper Execution & Kill Switch | `GET /api/v1/trading/positions` |
| `/markets` | Real-Time Feeds & Market Calendar | `GET /api/v1/markets/sessions` |
| `/engines` | 12 Independent Market Engines Manager | `GET /api/v1/markets/engines` |
| `/opportunities` | Cross-Engine Net Edge Opportunity Matrix | `GET /api/v1/trading/opportunities` |
| `/ai-lab` | AI Model Registry, Routing & Ollama | `GET /api/v1/ai/models` |
| `/integrations` | Broker Sandbox & Data Feed Connectors | `GET /api/v1/integrations/status` |
| `/infrastructure` | VPS Telemetry, Docker & Port Audit | `GET /api/v1/infra/telemetry` |
| `/security` | MFA TOTP, Active Sessions & Vault | `GET /api/v1/security/sessions` |
| `/operations` | Worker Heartbeat, Leases & Backups | `GET /api/v1/trading/operations/telemetry` |
| `/reports` | EOD Statements & Compliance Logs | `GET /api/v1/system/audit-logs` |
| `/settings` | Global Preferences & Notification Webhooks| `GET /api/v1/system/config` |
| `/setup` | VPS Deployment Guide & Checklist | `GET /api/v1/system/health` |

---

## 2. DEPRECATED URL REDIRECTION

- `localhost:*` -> Restricted to private Docker internal networking (`alpha_internal_net`).
- Obsolete secondary domains -> 301 Redirect to canonical `https://alphatrading305.com`.
