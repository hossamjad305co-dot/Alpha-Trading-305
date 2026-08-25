# ALPHA TRADING 305 — MASTER FORENSIC AUDIT REPORT
## UI / ARABIC / AI MODEL ARCHITECTURE / VERCEL & CLOUD DEPLOYMENT
**Report Type:** Deep-Dive Root-Cause Forensic Architecture & Deployment Audit  
**Date:** August 25, 2026  
**Auditor Role:** Senior Quantitative Developer, Quant Researcher, Lead Systems & Cloud Architect  
**Project Root:** `C:\Users\pc\.gemini\antigravity-ide\scratch\alpha-trading-305`  
**Secondary Path:** `C:\وكيل تداول`  
**Repository:** `https://github.com/hossamjad305co-dot/Alpha-Trading-305.git` (Branch: `develop`)

---

## 1. Executive Summary

A comprehensive, read-only forensic audit was conducted across the entire **ALPHA TRADING 305** codebase, user interface, AI model routing layer, API connectivity, and cloud deployment pipeline.

### Core Verdict
The Owner's perception that *"the website/dashboard is unfinished, relying on old models, inconsistent in Arabic, and not feeling like an institutional terminal"* is **100% technically justified and rooted in 4 major architectural and deployment bottlenecks**:

1. **Uncommitted Git & Stale Vercel Deployment (P0 Blocker):**
   The remote GitHub repository (`develop` and `main`) is frozen at commit `03502b6`. All recent implementations—including the 12 Independent Market Engines, Master Operations Hub, Arabic i18n, VPS Manager, AI Keys Pool, and `vercel.json`—exist only as uncommitted files in the local workspace. Consequently, any active Vercel deployment is building days-old code lacking modern routes and components.
2. **Frontend-to-Backend Localhost Hardcoding & Severance (P0 Blocker):**
   `apps/dashboard/app/control-center/page.tsx` and `capital-allocator-panel.tsx` contain direct `fetch("http://localhost:8000/...")` calls instead of using the parameterized `apiUrl()` helper. When deployed on Vercel (`https://...vercel.app`), client browsers block these calls due to Mixed Content / CORS, causing the dashboard to silently swallow errors and freeze on static/mock state.
3. **Frontend Hardcoded Model Lists vs Dynamic Backend Registry (P1 Critical):**
   While the backend `ai/registry/model_registry.py` defines dynamic multi-asset capability tiers and requested models, frontend components (`model-routing.tsx`, `ai-operations.tsx`) render hardcoded static arrays displaying outdated model names (`gpt-4o`, `claude-3-5-sonnet`, `gemini-1.5-pro`) and simulated "ONLINE" health statuses.
4. **Backend Cloud Deployment Absence (P0 Blocker):**
   The FastAPI backend is executed only on `localhost:8000` (or VPS). `NEXT_PUBLIC_API_URL` is unconfigured on Vercel, meaning the Next.js edge frontend has no public API gateway to connect to.

---

## 2. Project Inventory & Repository Structure

| Path | Purpose | State | Last Commit / Activity | Referenced By | Safe to Remove? | Risk Level |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `C:\Users\pc\...\alpha-trading-305` | Active Monorepo Source Code (Core, Backend, Dashboard) | **ACTIVE** | `03502b6` + Uncommitted Local Changes | All system services | **NO** (Primary Source) | Critical |
| `C:\وكيل تداول` | Export Directory for Historical PDFs, Blueprint Word Docs & Dossiers | **LEGACY / ARTIFACTS** | Static Exports (Aug 21-25) | User Reference | **KEEP AS ARCHIVE** | None (Docs only) |
| `apps/dashboard/` | Next.js 15.2.1 Frontend Web Terminal | **ACTIVE** | Local uncommitted | Vercel Deployment | **NO** | Critical |
| `apps/api/` | FastAPI Institutional REST Gateway | **ACTIVE** | Local uncommitted | Dashboard & Brokers | **NO** | Critical |
| `core/` | Quant Engine, Risk Engine, Sizers, Broker Gateways, Supabase Bridge | **ACTIVE** | Local uncommitted | Backend / CLI / Daemons | **NO** | Critical |
| `ai/` | Multi-Asset Agent Swarm, Model Registry, Routing, Cost Governor | **ACTIVE** | Local uncommitted | API & Research Lab | **NO** | Critical |

---

## 3. Actual Dashboard Screen-by-Screen Reality

| Screen / Component | Route / Path | Implementation Reality | Backend Connected? | Data Source | Key Defect / Observation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Root Home** | `/` | Implemented | Disconnected on Vercel | Direct `ControlCenterPage` render | Relies on local client redirect |
| **Master Operations Hub** | `/control-center` (Tab 1) | Implemented | Local Only | `useState` + Local calculation | Calculates Kelly & Lot sizing locally; mock broker pings |
| **Command Cockpit** | `/control-center` (Tab 2) | Implemented | Disconnected on Vercel | Hardcoded initial state | `fetch("http://localhost:8000")` fails on cloud |
| **Trading Engine Panel** | `/control-center` (Tab 3) | Implemented | Disconnected on Vercel | Mock fallback state | Expects backend metrics payload |
| **Investment Engine Panel** | `/control-center` (Tab 4) | Implemented | Disconnected on Vercel | Mock fallback state | Displays static asset allocations |
| **Model Routing Panel** | `/control-center` (Tab 10) | Partially Mock | Disconnected | Hardcoded Array in TSX | Displays hardcoded `claude-3-5-sonnet`, fake 420ms pings |
| **VPS Manager Panel** | Embedded in Master Ops | Implemented | Standalone / Mock Ping | Client-side `setTimeout` | Simulation mode until connected to live Supabase |
| **AI Keys Pool Panel** | Embedded in Master Ops | Implemented | Standalone | Local `useState` | Rotates in-browser keys; requires backend vault sync |
| **Credentials Center** | `/settings/credentials` | Implemented | Disconnected on Vercel | `fetch(apiUrl(...))` | Requires live `NEXT_PUBLIC_API_URL` to reach vault |

---

## 4. UI Quality & Terminal Aesthetics Forensic Audit

1. **Information Density & Visual Hierarchy:**
   - The UI mixes deep institutional dark-theme components with occasional oversized cards and legacy button styling.
   - Sections like `market-control-panel.tsx` (13.5 KB) and `performance-optimization-panel.tsx` (18.3 KB) contain excessive nested accordion divs that cause vertical visual fatigue.
2. **Error & Loading States:**
   - Network failure handling in `apps/dashboard/app/control-center/page.tsx` uses silent `try...catch` blocks with empty catch clauses, giving zero visual feedback to the operator when API calls fail.
3. **Dangerous Actions & Risk Prominence:**
   - The Armed Live execution modal and Master Kill-Switch are prominent and well-protected with confirmation inputs, but their trigger endpoints must be authenticated against the backend.

---

## 5. Arabic / RTL Forensic Audit & Policy Compliance

### Desired Terminology Policy:
- **General Navigation & Explanations:** Clean, native Arabic (`مركـز العمليات ورأس المال`, `تطبيق وتحديث المحفظة`, `قفل الخسارة اليومي`).
- **Standardized Financial / Technical Terms:** Kept in recognizable English/Latin standard notation (`Forex`, `Crypto`, `Equities`, `ETFs`, `Options`, `Futures`, `NAV`, `P&L`, `Sharpe`, `R:R`, `ATR`, `HMM`, `AI`, `API`, `MT5`, `IBKR`).

### Audit Findings:
1. **i18n Context Infrastructure:**
   - [`apps/dashboard/lib/i18n.tsx`](file:///C:/Users/pc/.gemini/antigravity-ide/scratch/alpha-trading-305/apps/dashboard/lib/i18n.tsx) implements bidirectional toggle (`ar` / `en`), `dir="rtl"`, and Cairo/Inter fonts.
2. **Incomplete Sub-component Coverage:**
   - While `master-operations-center.tsx`, `vps-manager-panel.tsx`, `ai-keys-pool-panel.tsx`, and sidebar navigation are fully wired to `useI18n()`, sub-panels like `opportunity-flow.tsx`, `trade-decisions.tsx`, and `market-control-panel.tsx` contain embedded raw English strings.
3. **RTL Directional Layout Glitches:**
   - Specific chevron icons and badge indicators in nested market lists lack `rtl:rotate-180` or `rtl:space-x-reverse`, causing slight alignment awkwardness in pure Arabic mode.

---

## 6. AI Model Stack Forensic Matrix

| Provider | Registered Model ID | Family | Tier | Status in Registry | Status in Router | Status in Frontend | Actually Connected? | Deprecated? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **OpenAI** | `gpt-5.6` | GPT-5.6 | L3 | Requested / Unverified | Fallback to `o3-mini` | Not displayed | **No** (Placeholder) | No |
| **OpenAI** | `gpt-5.6-sol` / `terra` / `luna` | GPT-5.6 | L2/L3 | Requested / Persona | Mapped to `gpt-4o-mini`/`gpt-4o` | Not displayed | **No** (Persona) | No |
| **OpenAI** | `gpt-4o` / `gpt-4o-mini` | GPT-4o | L1/L2 | ACTIVE | Active | Hardcoded in TSX | If key provided | No |
| **OpenAI** | `o3-mini` / `o1` | Reasoning | L3 | ACTIVE | Active (Quant) | Hardcoded in TSX | If key provided | No |
| **OpenAI** | `gpt-3.5-turbo` | GPT-3.5 | L1 | Deprecated | Blocked | Not used | No | **YES** |
| **Anthropic** | `claude-3-7-sonnet-20250219` | Claude 3.7 | L3 | ACTIVE | Active (Supervisor) | Hardcoded in TSX | If key provided | No |
| **Anthropic** | `claude-3-5-sonnet-20241022` | Claude 3.5 | L2 | ACTIVE | Active (Market/Risk) | Hardcoded in TSX | If key provided | No |
| **Anthropic** | `claude-3-5-haiku-20241022` | Claude 3.5 | L1 | ACTIVE | Active (Fast Screen) | Hardcoded in TSX | If key provided | No |
| **Anthropic** | `claude-2.1` / `instant-1.2` | Claude 2 | L1/L2 | Deprecated | Blocked | Not used | No | **YES** |
| **Google** | `gemini-2.0-flash` | Gemini 2.0 | L1 | ACTIVE | Active (Screening) | Displayed | If key provided | No |
| **Google** | `gemini-1.5-pro` | Gemini 1.5 | L2 | ACTIVE | Active (Macro) | Hardcoded in TSX | If key provided | Older Gen |
| **Google** | `gemini-1.0-pro` | Gemini 1.0 | L1 | Deprecated | Blocked | Not used | No | **YES** |
| **DeepSeek** | `deepseek-chat` (V3) | DeepSeek V3 | L2 | ACTIVE | Active | Displayed | If key provided | No |
| **DeepSeek** | `deepseek-reasoner` (R1) | DeepSeek R1 | L3 | ACTIVE | Active (Quant/Veto) | Hardcoded in TSX | If key provided | No |
| **Kimi/Moonshot**| `moonshot-v1-8k` / `32k` / `128k` | Kimi | L1/L2 | ACTIVE | Active (Theses) | Hardcoded in TSX | If key provided | No |
| **Kimi/Moonshot**| `kimi-k2.5` | Kimi | L3 | ACTIVE | Active (Flagship) | Displayed | If key provided | No |
| **Magnific** | `magnific-upscale-v1` | Visual | VISUAL | ACTIVE | Active (Chart Only) | Displayed | If key provided | No |
| **Safety Baseline**| `mock-safety-engine` | Rule-based | L0 | ACTIVE | Universal Fallback | Active | **YES (Always)** | No |

---

## 7. Model Routing Audit by Specialist Role

| Major Role | Primary Model | Secondary Model | Fallback Model | Reality & Routing Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **QUANT ANALYST** | `o3-mini` | `deepseek-reasoner` | `mock-safety-engine` | Falls back to L0 pure quant math |
| **MARKET ANALYST** | `claude-3-5-sonnet-20241022` | `gpt-4o` | `claude-3-5-haiku-20241022` | Falls back to Fast AI or Quant |
| **MACRO ANALYST** | `moonshot-v1-32k` | `gemini-1.5-pro` | `gpt-4o` | Long-context macro thesis synthesis |
| **INVESTMENT STRATEGIST** | `gpt-4o` | `moonshot-v1-128k` | `gemini-1.5-pro` | Multi-asset portfolio allocation |
| **DEVIL'S ADVOCATE** | `claude-3-5-sonnet-20241022` | `o3-mini` | `deepseek-reasoner` | Adversarial thesis challenge |
| **DEBATE SUPERVISOR** | `claude-3-7-sonnet-20250219` | `claude-3-5-sonnet` | `mock-safety-engine` | Synthesizes consensus & approval |
| **VISUAL CHART SPECIALIST**| `magnific-upscale-v1` | `mock-safety-engine` | `mock-safety-engine` | Strictly visual chart super-resolution |

---

## 8. Provider Connectivity & Zero-Cost Quant Reality

1. **Current Environment State:**
   - There are NO live external API keys populated in `.env`.
   - `core/config/settings.py` enforces `ZERO_TOKEN_QUANT_MODE = True`.
   - All trade signals, regime classifications, and risk checks operate on **local mathematical quant models (4-Tier MTF + HMM + 1.8x ATR)** with **$0.00 token spend**.
2. **Multi-AI Account Pool:**
   - Added in [`apps/dashboard/components/control-center/ai-keys-pool-panel.tsx`](file:///C:/Users/pc/.gemini/antigravity-ide/scratch/alpha-trading-305/apps/dashboard/components/control-center/ai-keys-pool-panel.tsx), allowing the operator to input free-tier Gemini (15 RPM / 1500 RPD) and Groq keys with auto-rotation.

---

## 9. Vercel & GitHub Deployment Forensic Audit

1. **Git Repository Status:**
   - Remote URL: `https://github.com/hossamjad305co-dot/Alpha-Trading-305.git`
   - Active Branch: `develop`
   - Latest Remote Commit: `03502b6`
   - **Root Cause of 404 / Old Build on Vercel:** Vercel automatically deploys commits pushed to GitHub. Because recent developments (such as `vercel.json`, Arabic i18n, and Master Operations Center) have not been committed and pushed to `origin/develop`, Vercel has been building an obsolete state.
2. **Monorepo Directory Structure:**
   - Vercel must build `apps/dashboard`.
   - We created `apps/dashboard/vercel.json` and a root `vercel.json` with `"outputDirectory": "apps/dashboard/.next"` to handle both monorepo root imports and subfolder deployments.
3. **Environment Variables on Vercel:**
   - Required Vercel Production Environment Variables:
     - `NEXT_PUBLIC_SUPABASE_URL`
     - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
     - `NEXT_PUBLIC_API_URL` (Pointing to the public FastAPI server URL)

---

## 10. Production Readiness Gap & Problem Classification

| Defect / Gap Area | Current State | Target State | Severity | Root Cause |
| :--- | :--- | :--- | :--- | :--- |
| **Vercel Live Code Sync** | Remote GitHub at `03502b6` (stale) | Remote GitHub synced with all local code | **P0 (Blocker)** | Uncommitted local workspace |
| **Frontend API Calls** | `fetch("http://localhost:8000")` | `fetch(apiUrl("/api/v1/..."))` | **P0 (Blocker)** | Hardcoded localhost strings in TSX |
| **Backend Public Hosting** | Running locally on port 8000 | Deployed on Cloud/VPS with public HTTPS | **P0 (Blocker)** | No public API endpoint configured |
| **AI Model UI Telemetry** | Hardcoded arrays in TSX | Dynamic fetch from `/api/v1/control-center/models` | **P1 (Critical)** | Static mock matrices in components |
| **Arabic Sub-panel Translations** | Embedded English in sub-tabs | 100% covered by `useI18n()` dictionary | **P2 (High)** | Partial component translation |
| **Vercel Project CLI Link** | Unlinked locally | Linked via Vercel CLI | **P2 (High)** | Missing `.vercel/project.json` |

---

## 11. Recommended Target Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│               1. VERCEL PRODUCTION DEPLOYMENT (Next.js 15)             │
│  - Hosted on Vercel Edge (`https://your-domain.vercel.app`)            │
│  - Master Operations Hub • Arabic/RTL • VPS Manager • Multi-AI Pool   │
│  - Parameterized API Client (`NEXT_PUBLIC_API_URL`)                    │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │ HTTPS REST / WebSockets
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   2. SUPABASE REALTIME CLOUD DB                        │
│  - `bot_config` • `active_positions` • `vps_nodes` • `ai_keys_pool`    │
└──────────────────────────────────▲─────────────────────────────────────┘
                                   │ Bidirectional 500ms Stream
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                 3. INSTITUTIONAL VPS QUANT BACKEND                     │
│  - FastAPI REST Gateway (`apps/api/main.py`)                           │
│  - Pure Quant Engine (4-Tier MTF + HMM Regimes + Kelly Sizing)         │
│  - Supabase Sync Bridge (`core/bridge/supabase_bridge.py`)             │
│  - Antigravity IDE MCP Server (`core/mcp/mcp_server.py`)               │
│  - Institutional Broker Gateway (MT5 ECN • IBKR • Binance)             │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 12. Verification & Next Phase Checklist

- [ ] **Stage 1 (Git & Deployment):** Commit all verified local changes and push to `origin/develop` and `origin/main`.
- [ ] **Stage 2 (API Client Normalization):** Replace all hardcoded `"http://localhost:8000"` occurrences in `control-center/page.tsx` and `capital-allocator-panel.tsx` with `apiUrl()`.
- [ ] **Stage 3 (Dynamic AI Models):** Wire `model-routing.tsx` and `ai-operations.tsx` directly to the `/api/v1/control-center/models` backend response.
- [ ] **Stage 4 (Comprehensive Arabic Coverage):** Complete `useI18n()` translations across all 12 market engine sub-panels while preserving standard technical financial terminology.
- [ ] **Stage 5 (Vercel Environment Setup):** Set `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_SUPABASE_URL`, and `NEXT_PUBLIC_SUPABASE_ANON_KEY` in Vercel project settings and trigger production build.
