# CHANGELOG — COMPLETE FULL-STACK REPAIR & ENHANCEMENTS
**ALPHA TRADING 305 (AIFOS-V1)**
**Release Version:** v1.2.0-PROD | **Date:** August 26, 2026

---

## 1. SUMMARY OF REPAIRS & ENHANCEMENTS

### A. Frontend Runtime Crash & Null-Safety Fixes
- **Root Cause Diagnosed:** In `apps/dashboard/components/control-center/audit-ledger.tsx`, the component attempted `.filter()` on an undefined `logs` prop when navigating to Audit Trail, causing `TypeError: Cannot read properties of undefined (reading 'filter')` and a complete React white-screen crash on Vercel.
- **Fix:** Rewrote `AuditLedger` with default empty array fallback `(logs = [])`, live asynchronous fetching from `/api/v1/control-center/audit-logs`, severity filtering, search indexing, and cryptographic SHA-256 hash validation.
- **Defensive Safeguard:** Built reusable `ErrorBoundary` in `apps/dashboard/components/control-center/error-boundary.tsx` and wrapped all Control Center sections (`SimpleHomeOverview`, `RiskControlPanel`, `SecurityCenterPanel`, `AuditLedger`, `IntegrationsHub`).

### B. Authentication Hardening & Admin Bootstrap
- **Database Schema Upgrades:** Added `must_change_password` (BOOLEAN), `failed_attempts` (INTEGER), `locked_until` (DATETIME), `oauth_provider` (VARCHAR), `oauth_id` (VARCHAR), `token_version` (INTEGER), and `last_login_at` (DATETIME) to `User` table in `core/database/models.py`.
- **Automated Migration Script:** Created `scripts/migrate_db.py` to apply forward-compatible SQLite and PostgreSQL schema migrations safely without data loss.
- **Admin Bootstrap Script:** Created `scripts/bootstrap_admin.py` generating high-entropy temporary credentials for `admin305`, writing them once to `PRIVATE_BOOTSTRAP_CREDENTIALS.txt` (gitignored), and flagging `must_change_password=True`.
- **Brute-Force Lockout:** Upgraded `apps/api/routers/auth.py` with 5-attempt account lockout (15-minute cool-down), `POST /change-password`, `POST /logout`, `POST /logout-all` (invalidating all sessions via `token_version` increment), HTTP-only session cookies, and Google/Facebook OAuth redirect handlers.

### C. MFA Engine & Multi-Channel OTP Hub
- **Time-Drift Tolerance:** Upgraded `core/security/mfa.py` with RFC 6238 time-drift window (+/- 30 seconds) and secret reset.
- **Single-Use Recovery Codes:** Enforced permanent one-time burn on emergency recovery codes upon successful redemption.
- **Real Channel Statuses:** Added `get_channel_statuses()` in `core/security/mfa.py` and `GET /api/v1/security/otp/channels/status` in `apps/api/routers/security.py`, reporting truthful status ("Connected" vs "Not configured") without simulated fake connections.

### D. Centralized Integrations Hub (8 Categories)
- **Unified Catalog Router:** Implemented `apps/api/routers/integrations.py` with 8 distinct categories:
  1. AI Providers (OpenAI, xAI, Anthropic, Gemini, DeepSeek, Kimi, Magnific, Local LLM)
  2. Developer Tools (Supabase, Vercel, GitHub, Google Antigravity SDK)
  3. Market Data & News (FRED, SEC EDGAR, Alpha Vantage, Polygon, FMP, NewsAPI)
  4. Brokers & Sandboxes (Alpaca Paper, Binance Testnet, Interactive Brokers Gateway, Coinbase Sandbox)
  5. Google Ecosystem (Google Antigravity SDK, Google Workspace Studio, Google Cloud Storage)
  6. Automation & Webhooks (Google Workspace Studio, n8n, Telegram, Discord)
  7. Security & OTP (Authenticator App TOTP, Twilio SMS, WhatsApp Business, SMTP Email)
  8. Open Source Alternatives (CCXT, TA-Lib, OpenBB, TradingView Lightweight Widgets)
- **AES-256-GCM Vault Integration:** Direct encrypted credential storage with masked identifiers (e.g. `sk-...4a9f`).
- **Live Diagnostics & Test Probes:** Real-time ping/health testing across providers with live status feedback.
- **Google Workspace Studio Webhook:** Ingests document generation events with HMAC-SHA256 signature verification.
- **Control Center UI:** Built `apps/dashboard/components/control-center/integrations-hub.tsx` and integrated it into the Control Center navigation menu.

### E. xAI Grok Adapter & Multi-Model Swarm Orchestrator
- **xAI Adapter:** Created `ai/providers/xai_provider.py` with `grok-4.6`, `grok-2-1212`, `grok-2-vision-1212`, structured JSON output, tool calling, and zero-token quant fallback.
- **Model Registry Update:** Registered `AIProviderName.XAI` and Grok models in `ai/registry/model_registry.py`.
- **8-Role Swarm Deliberation:** Built `ai/orchestration/multi_model_orchestrator.py` implementing parallel dispatches across 8 specialist roles:
  1. Task Router
  2. Market Data Analyst
  3. Quantitative Analyst
  4. Fundamental / Macro Analyst
  5. News & Sentiment Analyst
  6. Risk Analyst
  7. Adversarial Critic (Devil's Advocate)
  8. Final Judge / Synthesizer
- **Deterministic Risk Engine Gate:** Proposals are passed to `DeterministicRiskEngine`. Any risk violation results in immediate rejection and **0 broker calls**.

### F. Self-Hosted VPS Infrastructure & Deployment Stack
- **Docker Compose Production:** Created `docker-compose.prod.yml` provisioning 8 services: Nginx, Next.js Dashboard, FastAPI API, Celery Worker, TimescaleDB/PostgreSQL, Redis, Qdrant, Prometheus.
- **Nginx Reverse Proxy:** Created `infrastructure/nginx/nginx.conf` with TLS 1.3, rate limiting, and reverse proxy routing.
- **Automation Scripts:** Built `scripts/deploy_vps.sh`, `scripts/rollback_vps.sh`, `scripts/backup_restore.sh`, and `scripts/health_check.sh`.
- **Manual:** Authored `VPS_DEPLOYMENT_GUIDE.md`.

---

## 2. TEST RESULTS SUMMARY

- **Backend Pytest Suite:** 379 / 379 tests passed (100% pass rate in 16.36s).
- **Frontend Next.js Build:** Production build completed in 37.3s with zero errors across all 6 static & dynamic routes.
