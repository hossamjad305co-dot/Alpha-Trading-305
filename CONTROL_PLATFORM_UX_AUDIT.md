# CONTROL PLATFORM UX AUDIT & INVENTORY
**ALPHA TRADING 305 — AIFOS-V1**
**Audit Date:** August 26, 2026 | **Author:** Lead Systems Architect & UX Engineer

---

## 1. EXECUTIVE SUMMARY

The previous iteration of the Control Center successfully demonstrated backend data integration, Mode D security HUDs, and Arabic RTL rendering. However, it operated predominantly as a **read-only telemetry and reporting console** rather than a **practical operator management platform**.

### Core Limitations Identified:
1. **Overcrowded One-Page Topology:** 34 disparate panels were mounted inside one heavy viewport (`apps/dashboard/components/control-center/master-operations-center.tsx`), causing visual fatigue, scrolling friction, and performance bottlenecks.
2. **Missing Dynamic Management Actions:** While policies were displayed, operators lacked functional `+ Add Provider`, `+ Add Model`, `+ Add Data Source`, `+ Add Broker`, `+ Add Server`, `+ Create Strategy`, and `+ Create Risk Profile` workflows.
3. **Hard-Coded Component Enums:** Adding a new AI model or market data feed previously required source code modification.
4. **Lack of In-UI Testing & Data Preview:** Operators could not test an incoming webhook, inspect WebSocket tick latency, or preview field mappings before committing to storage.

---

## 2. INVENTORY OF MISSING VS NEW PRACTICAL CAPABILITIES

| Functional Area | Previous State (Static/Read-Only) | Upgraded Practical Control Platform |
| :--- | :--- | :--- |
| **AI Providers** | Displayed fixed list of 5 providers | Dynamic CRUD + Multi-step `+ Add Provider` wizard (OpenAI, Grok, Gemini, Anthropic, DeepSeek, Ollama, vLLM) + Vault Key Storage + Real Connection Test |
| **AI Models** | Hard-coded model strings | Dynamic `+ Add Custom Model` + Automatic Model Discovery + Cost per 1K Tokens + Capability Tags |
| **Multi-Model Swarm** | Fixed 8-role pipeline | Visual Workflow Editor (`+ Create AI Workflow`) + Assignable Roles + Debate Rounds + Voting Weights + Cost Ceilings |
| **Market Data Feeds** | Fixed simulated tickers | Dynamic `+ Add Data Source` wizard + REST/WebSocket/RSS support + Visual JSON Field Mapper + Live Data Preview + Stale Watchdog |
| **Broker Sandboxes** | Static connection badge | Dynamic `+ Add Broker` + Test Order Dispatch + Position Reconciliation + Rate-Limit Configuration |
| **VPS Infrastructure** | Read-only metrics | Dynamic `+ Add Server` + SSH Vault Reference + Health Telemetry + Server-Side Safe Action Allowlist (`restart`, `backup`, `health`) |
| **Endpoint URLs** | Hard-coded `.env` variables | Dynamic Application Endpoint Management (Frontend, API, WS, OAuth, Webhooks, CORS) with In-UI Test & Save |
| **Strategies & Risk** | Hard-coded constants | Dynamic `+ Create Strategy` and `+ Create Risk Profile` with parameterized backend enforcement |
| **Dashboard Layout** | Static grid | Fully Customizable Widget Grid (Add/Remove/Reorder/Resize) with per-user persistent database storage |
| **First-Run Onboarding** | None | Interactive 13-step setup checklist with progressive completion tracking |

---

## 3. DESIGN PRINCIPLES FOR THE REDESIGNED PLATFORM

1. **Clean Institutional Visual Hierarchy:** Dark navy foundation (`#0a0f1d`), controlled turquoise primary accent (`#00e5ff`), emerald green (`#10b981`) for verified healthy states, and crimson red (`#ef4444`) strictly reserved for destructive or risk-veto events.
2. **Bilingual Typography & Native RTL:** Flawless English (LTR) and Arabic (RTL) powered by the Google Cairo font family.
3. **Dedicated Modular Routing:** Replaced single-page monolithic cockpit with 9 focused, high-productivity workspaces (`/overview`, `/trading`, `/markets`, `/ai-lab`, `/integrations`, `/infrastructure`, `/security`, `/reports`, `/settings`).
4. **Zero Client-Side Secret Exposure:** All credentials, private SSH keys, and API tokens are encrypted via AES-256-GCM in the backend vault and referenced only by masked UUID identifiers.
