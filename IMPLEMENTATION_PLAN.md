# IMPLEMENTATION PLAN — ALPHA TRADING 305 (AIFOS-V1)
**Comprehensive Full-Stack Repair, Architecture Hardening & Feature Delivery**
**Lead Architect:** Senior Full-Stack Architect, AI Systems Engineer & DevOps Lead

---

## 1. OBJECTIVES & HIGH-LEVEL GOALS

1. **Repair All Production & UI Defects:** Eliminate the client-side crash in `AuditLedger` and any other unprotected component, adding robust ErrorBoundaries, loading states, and correlation-ID logging.
2. **Deliver Real Authentication & Account Connection:** Implement local auth with bootstrap `admin305` user, temporary password saved to ignored `PRIVATE_BOOTSTRAP_CREDENTIALS.txt`, change-on-first-login, Google OAuth/OIDC connect flow, HTTP-only secure cookies, CSRF protection, rate limiting, and account lockout.
3. **Genuine TOTP & Multi-Channel OTP Hub:** Deliver RFC 6238 TOTP with QR codes, manual setup keys, time-drift tolerance (+/- 30s), recovery codes with single-use burning, email OTP via SMTP, and accurate status reporting for external SMS/WhatsApp providers (never fake active).
4. **Centralized Integrations Hub:** Replace scattered links with an 8-category Integrations Hub (AI Providers, Developer Tools, Market Data, Brokers, Google Tools, Automation, Security, Open-Source) with live test diagnostics, connect/disconnect flows, and AES-256-GCM vault persistence.
5. **AI Model Registry Upgrade & xAI/Grok Provider:** Build official xAI adapter (`grok-2`, `grok-4.6`), OpenAI Responses API adapter (`gpt-5.6` personas, `o3-mini`, `gpt-4o`), live model discovery & health checks, and fallback chains.
6. **Multi-Model Collaborative Orchestration Engine:** Implement 8-role multi-agent swarm (Task Router, Market Data, Quant, Fundamental/Macro, News/Sentiment, Risk, Adversarial Critic, Final Judge) with parallel analysis, structured schema outputs, cross-critique rounds, contradiction detection, judge synthesis, and deterministic risk engine handoff.
7. **16-Reference Analysis Matrix:** Build `INTEGRATION_AND_ALTERNATIVES_MATRIX.md` with legal, licensing, official API, and free/open-source alternative mappings.
8. **Developer & Creative Tools Gateway:** Integrate Cursor, Lovable, Antigravity, Codex, Google Workspace Studio webhook receiver (with HMAC signature verification), and Google Flow export/import handoff.
9. **VPS Self-Hosted Production Stack:** Deliver complete `docker-compose.prod.yml`, Nginx reverse proxy config, automated database migrations, deployment/rollback/backup scripts, and `VPS_DEPLOYMENT_GUIDE.md`.
10. **Evidence-Based QA & Reports:** Execute full backend tests, frontend builds, TypeScript checks, Playwright e2e verification, and generate comprehensive documentation and reports.

---

## 2. DETAILED PHASE BREAKDOWN

### Phase 1: Frontend Defect Repair & Error Boundaries
* **Files:**
  - `apps/dashboard/components/control-center/audit-ledger.tsx` (add default `logs = []`, live fetch, severity filters)
  - `apps/dashboard/components/control-center/error-boundary.tsx` (create reusable React ErrorBoundary)
  - `apps/dashboard/app/control-center/page.tsx` (integrate ErrorBoundary, wire live audit logs)
  - `apps/dashboard/lib/api.ts` (add structured client logging, Request ID header, retry logic)

### Phase 2: Production Authentication, Bootstrap User & OAuth
* **Files:**
  - `core/security/auth.py` (session management, refresh tokens, lockout, password change)
  - `apps/api/routers/auth.py` (endpoints: `/login`, `/change-password`, `/logout`, `/logout-all`, `/me`, `/oauth/google`, `/oauth/facebook`)
  - `core/database/models.py` (ensure User model supports `must_change_password`, `failed_attempts`, `locked_until`, `sessions`)
  - `scripts/bootstrap_admin.py` (generate `admin305` temporary credentials into `PRIVATE_BOOTSTRAP_CREDENTIALS.txt`)
  - `apps/dashboard/components/control-center/auth-modal.tsx` (login & account connection modal)

### Phase 3: Functional TOTP & Multi-Channel OTP Hub
* **Files:**
  - `core/security/mfa.py` (TOTP generation with PyOTP/manual RFC 6238, QR code SVG, manual key, clock drift tolerance, recovery code burn)
  - `apps/api/routers/security.py` (endpoints: `/totp/enroll`, `/totp/verify`, `/totp/reset`, `/otp/send`, `/otp/verify`, `/recovery/verify`)
  - `apps/dashboard/components/control-center/security-center-panel.tsx` (interactive TOTP QR display, manual secret key, recovery codes display, provider status badges)

### Phase 4: Centralized Integrations Hub
* **Files:**
  - `apps/api/routers/integrations.py` (endpoints for 8 integration domains: catalog, connect, test, disconnect, webhooks)
  - `apps/dashboard/components/control-center/integrations-hub.tsx` (rich categorized cards with status badges, connection modals, test buttons, docs)
  - `apps/dashboard/app/control-center/page.tsx` (add "integrations" top-level tab)
  - `apps/dashboard/lib/i18n.tsx` (add Arabic & English translations for all integration domains)

### Phase 5: AI Model Registry Upgrade & xAI Adapter
* **Files:**
  - `ai/providers/xai_provider.py` (official xAI Grok adapter)
  - `ai/providers/openai_provider.py` (Responses API support)
  - `ai/registry/model_registry.py` (update registry with xAI models, verified capabilities, dynamic discovery)
  - `apps/api/routers/ai.py` or `control_center.py` (endpoints: `/ai/models/discover`, `/ai/models/verify`)
  - `apps/dashboard/components/control-center/model-routing.tsx` (interactive model discovery & verification button)

### Phase 6: Multi-Model Collaborative Swarm
* **Files:**
  - `ai/orchestration/multi_model_orchestrator.py` (8-role multi-agent debate, parallel dispatch, cross-critique, synthesis)
  - `ai/structured_output/schemas.py` (Pydantic schemas for role outputs, critique matrices, synthesis reports)
  - `apps/api/routers/research.py` (wire collaborative swarm analysis endpoint)
  - `apps/dashboard/components/control-center/trade-decisions.tsx` & `agent-command-center.tsx` (render multi-model debate results)

### Phase 7: Developer Tools & Creative Webhooks
* **Files:**
  - `integrations/google/workspace_studio.py` (webhook receiver, signature validation, retry handler)
  - `integrations/google/flow_adapter.py` (export/import workflow & deep links)
  - `apps/api/routers/integrations.py` (mount `/integrations/webhooks/workspace-studio`)

### Phase 8: VPS Self-Hosted Infrastructure
* **Files:**
  - `docker-compose.prod.yml` (complete multi-container stack)
  - `infrastructure/nginx/nginx.conf` (Nginx reverse proxy, SSL, rate limiting)
  - `scripts/deploy_vps.sh` & `scripts/rollback_vps.sh` & `scripts/backup_restore.sh`
  - `VPS_DEPLOYMENT_GUIDE.md`

### Phase 9: Testing, Verification & Reports
* **Files:**
  - `tests/unit/test_auth_and_otp.py` (comprehensive tests for auth, password change, TOTP, recovery codes, lockout)
  - `tests/unit/test_integrations_hub.py` (tests for integrations catalog, connection testing, vault storage, webhooks)
  - `tests/unit/test_xai_and_multi_model.py` (tests for xAI adapter and multi-model collaboration)
  - Generate all 10 required markdown reports and the Master PDF.

---

## 3. VERIFICATION & SAFETY CRITERIA

1. Zero client-side exceptions on any route or tab.
2. 100% passing automated test suite with extended test coverage.
3. `ENABLE_LIVE_EXECUTION = False` strictly preserved.
4. Clean Next.js 15 production build with 0 errors.
5. All 10 documentation deliverables published.
