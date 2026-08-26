# INTEGRATION & ALTERNATIVES MATRIX — ALPHA TRADING 305 (AIFOS-V1)
**Comprehensive Legal, Technical & Architectural Analysis of 16 Reference Systems**
**Date:** August 26, 2026 | **Author:** Senior Architect & Compliance Lead

---

## 1. REGULATORY & INTELLECTUAL PROPERTY COMPLIANCE POLICY

Alpha Trading 305 strictly adheres to the following principles:
1. **Zero Piracy / Zero Anti-Bot Bypassing:** No paywalls, subscriptions, CAPTCHAs, or anti-scraping protections are bypassed.
2. **Original Architecture:** All algorithms, UI components, risk governor models, and orchestrators are 100% original code.
3. **Open-Source License Attribution:** Permissive open-source licenses (MIT, Apache 2.0, BSD) are preserved with proper credit.
4. **Public & Free Alternative Priority:** Where third-party services are proprietary or paid, verified free alternatives (CFTC COT, FRED, SEC EDGAR, CCXT, OpenBB, TradingView lightweight widgets) or original mathematical algorithms are utilized.

---

## 2. DETAILED 16-REFERENCE EVALUATION MATRIX

| # | Reference Name | Feature Studied | License / Terms | Official API | Free-Tier Limits | Chosen Integration Method | Free / Open-Source Alternative | Internal Original Replacement | Status |
| :-: | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| **1** | **LiveAgent (v1.2.4)** | Multi-agent autonomous live dispatch | AGPL / Open Source | Yes (Local) | Self-hosted | Agent role abstraction | Local Async Agent Pool | `ai/orchestration/multi_model_orchestrator.py` | **VERIFIED** |
| **2** | **Promptive Sentry** | Prompt injection protection & guardrails | Proprietary Extension | No public API | Free extension | Local Regex/NLP Sentry | Rebuff / LlamaGuard rules | `ai/security/prompt_injection_guard.py` (Local HMAC & sanitizer) | **VERIFIED** |
| **3** | **ForexFundsFlow** | Cross-border currency fund flow analysis | Proprietary / Closed | No | Subscription | Public Macro Ingestion | CFTC COT Weekly Report + FRED Central Bank Balances | `core/markets/forex_market_engine.py` (Institutional Flow Tracker) | **VERIFIED** |
| **4** | **EA31337-Libre** | Algorithmic rules & Expert Advisor strategies | GPL-3.0 | MQL5 / C++ | Free Open Source | Strategy pattern inspiration | Backtrader / Custom Python Strategy Engine | `core/strategies/` (12 market specialist strategies) | **VERIFIED** |
| **5** | **Forex.com FX Dashboard** | Multi-currency strength & volatility meter | Proprietary Broker | Client API | Demo account | Mathematical Calculation | Yahoo Finance / CCXT Tick Ingestion | `apps/dashboard/components/control-center/markets-list-view.tsx` | **VERIFIED** |
| **6** | **ForexVitals** | Forex technical indicators & session timers | Copyrighted Web | No | Web only | UTC Market Session Clock | Standard Python datetime session calculations | `core/markets/forex_market_engine.py` (London/NY/Tokyo overlap) | **VERIFIED** |
| **7** | **TradingView Screener** | Multi-asset fundamental & technical filter | Proprietary SaaS | Paid (Enterprise) | Rate-limited Web | Official Free Widget / Internal Screener | OpenBB + TA-Lib + SEC EDGAR API | `core/investment/fundamental_screener.py` & `TradingViewWidget` | **VERIFIED** |
| **8** | **Finviz** | Heatmaps, P/E ratios, and stock screening | Commercial Web | Paid (Elite) | 15-min delay | Original D3/SVG Heatmap | Yahoo Finance + SEC EDGAR 10-K Ingestion | `apps/dashboard/components/control-center/simple-home-overview.tsx` | **VERIFIED** |
| **9** | **DailyForex** | Economic calendar & forex commentary | Commercial Media | RSS Only | Free RSS | RSS XML Parser | DailyForex RSS Feed + TradingEconomics Public RSS | `data/news/news_manager.py` (Clean RSS Ingestion) | **VERIFIED** |
| **10** | **Fx.co (Arabic)** | Multilingual Arabic technical analysis | Commercial Media | RSS Only | Free Public Web | High-fidelity i18n Dictionary | Native Cairo font + RTL layout context | `apps/dashboard/lib/i18n.tsx` (Dual Arabic RTL / English LTR) | **VERIFIED** |
| **11** | **Sucden Financial** | Institutional FX outlook & macro research | Financial Institution | No | Research PDF/Web | Macro Strategy Schema | FRED Economic Indicators + ECB/BOE Public Data | `core/markets/macro_regime.py` | **VERIFIED** |
| **12** | **Instagram Ref 1** | Dark-mode HUD design & glow aesthetics | Copyrighted Media | N/A (Visual Only) | N/A | Visual Styling Inspiration | Tailwind CSS + Custom CSS Variables | `apps/dashboard/app/globals.css` (Glassmorphism + Neon Cyan) | **VERIFIED** |
| **13** | **Instagram Ref 2** | Mobile responsive card layout | Copyrighted Media | N/A (Visual Only) | N/A | Visual Layout Inspiration | CSS Flex/Grid + Mobile Breakpoints | `apps/dashboard/components/control-center/ui-elements.tsx` | **VERIFIED** |
| **14** | **GoCharting** | Order flow footprint & volume profile | Proprietary SaaS | Paid | Limited Demo | In-memory Orderbook Math | CCXT Level 2 WebSocket Aggregator | `quant/indicators/technical.py` (Volume Weighted Profiles) | **VERIFIED** |
| **15** | **TradingView Charts** | Interactive charting canvas | Commercial / Free Widget | Official JS Widget | Free embeddable widget | Official Lightweight Charts Widget | TradingView Technical Analysis & Charting Embed | `apps/dashboard/components/control-center/tradingview-chart.tsx` | **VERIFIED** |
| **16** | **Public APIs Directory** | Directory of open public endpoints | MIT License | Public Directory | Varies by API | Curated Free API Roster | FRED, SEC EDGAR, Open-Meteo, Yahoo Finance | `apps/api/routers/integrations.py` (Verified Catalog) | **VERIFIED** |

---

## 3. SUMMARY OF FREE ALTERNATIVES DEPLOYED

1. **FRED (Federal Reserve Bank of St. Louis):** Zero-cost institutional source for US 10-Year Yields, 2-Year Yields, Inversion Curves, CPI, and Fed Funds Target Rate.
2. **SEC EDGAR API:** Free institutional source for public company 10-K, 10-Q, and 8-K filings via user-agent header.
3. **CFTC COT (Commitment of Traders):** Free weekly regulatory dataset for institutional and speculative positioning in currencies and commodities.
4. **CCXT & TA-Lib:** Open-source high-speed quantitative calculation libraries avoiding paid black-box technical indicator platforms.
5. **OpenBB Platform:** Modular open-source research environment for equities, fixed income, and commodities.
