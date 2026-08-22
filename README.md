# Alpha Trading 305 (AIFOS-V1)

[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js 15](https://img.shields.io/badge/Next.js-15.x-black.svg)](https://nextjs.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()
[![Paper Mode](https://img.shields.io/badge/Execution-Paper_Trading_Default-orange.svg)]()

> **Alpha Trading 305** is an institutional-grade, AI-powered financial research, quantitative analysis, portfolio simulation, backtesting, paper-trading, deterministic risk-management, news-intelligence, and multi-agent consensus platform.

---

## 🏛 System Architecture

```
                                  +---------------------------------------+
                                  |     Next.js 15 Dark Terminal UI       |
                                  |   (24 Institutional Research Views)   |
                                  +-------------------+-------------------+
                                                      | (REST / WebSockets)
                                                      v
+---------------------------------------------------------------------------------------------------------+
|                                        FastAPI Gateway (apps/api)                                       |
|  - JWT Auth & RBAC             - Credential Vault (AES-GCM)       - Rate Limiting & Audit Logging       |
+-------------------+---------------------------------+---------------------------------+-----------------+
                    |                                 |                                 |
                    v                                 v                                 v
+-----------------------------+     +-----------------------------+     +-----------------------------+
|      Data Subsystem         |     |     AI Research Subsystem   |     |    Execution Subsystem      |
|  - Market Feeds (Tick/Bar)  |     |  - Multi-Agent Debate       |     |  - Paper Broker Engine      |
|  - News & NLP Intelligence  |     |  - Model Router & Fallbacks |     |  - Order Book Simulation    |
|  - Macro & Fundamentals     |     |  - Structured Schema Parser |     |  - Portfolio & Ledger       |
|  - Data Quality Validator   |     |  - Invalidation Conditions  |     |  - Live Broker Guardrails   |
+--------------+--------------+     +--------------+--------------+     +--------------+--------------+
               |                                   |                                   |
               +-----------------+                 |                 +-----------------+
                                 |                 |                 |
                                 v                 v                 v
+---------------------------------------------------------------------------------------------------------+
|                                         CONSENSUS & QUANT ENGINE                                        |
|  - Dynamic Calibration Weighting (Brier/Accuracy)  - Technical Indicators & Factor Models (Vectorized)  |
|  - Regime Detector (Bull, Bear, Sideways, Vol)     - Contradiction & Debate Resolution                  |
+----------------------------------------------------+----------------------------------------------------+
                                                     |
                                                     v
+---------------------------------------------------------------------------------------------------------+
|                                      DETERMINISTIC RISK ENGINE                                          |
|  - Hard Position Sizing (Fixed/Kelly/Vol)          - Sector & Asset Concentration Limits                |
|  - Correlation Bounds                              - Max Drawdown Circuit Breakers (Daily/Total)        |
|                                       Decision: APPROVE | REDUCE | BLOCK                                |
+----------------------------------------------------+----------------------------------------------------+
                                                     |
                         +---------------------------+---------------------------+
                         |                                                       |
                         v                                                       v
+----------------------------------------------------+  +-------------------------------------------------+
|               BACKTESTING ENGINE                   |  |                 PAPER TRADING                   |
|  - Bar-by-Bar Event Simulation                     |  |  - Real-Time Tick Matching & Slippage           |
|  - Transaction Costs, Slippage & Spread            |  |  - Mark-to-Market Portfolio Ledger              |
|  - Walk-Forward Out-of-Sample Validation           |  |  - Position Reconciliation & Margin Check       |
+------------------------+---------------------------+  +------------------------+------------------------+
                         |                                                       |
                         +---------------------------+---------------------------+
                                                     |
                                                     v
+---------------------------------------------------------------------------------------------------------+
|                                        LEARNING & FEEDBACK ENGINE                                       |
|  - Multi-Horizon Outcome Evaluation (1h, 4h, 24h, 7d)  - Error Taxonomy Classification                   |
|  - Rolling Agent Calibration & Brier Tracking         - Strategy Promotion Gates (OOS & Paper)          |
+---------------------------------------------------------------------------------------------------------+
```

---

## 🔒 Core Safety & Risk Guardrails

1. **Zero-Trust AI Execution**: AI models (GPT-4o, Claude 3.5 Sonnet, Local LLMs) never directly execute live trades. All AI outputs are structured proposals parsed into strict Pydantic schemas.
2. **Deterministic Risk Invariance**: The hard-coded Python Risk Engine (`risk/engine.py`) has absolute veto power (`BLOCK`) and position clamping (`REDUCE`). Risk limits can never be bypassed.
3. **Paper Trading by Default**: `ENABLE_LIVE_EXECUTION=false` is enforced globally.
4. **No Withdrawal Capabilities**: There is zero code or API surface for initiating funds withdrawals.
5. **Encrypted Secret Vault**: User credentials are stored using AES-256-GCM encryption with Argon2/PBKDF2 key derivation.

---

## 🚀 Quick Start & Installation

### Prerequisites
- Python 3.12+
- Node.js 20+ & npm
- Docker & Docker Compose (optional for local non-containerized dev)
- Git

### 1. Clone & Environment Setup
```bash
git clone https://github.com/hossamjad305co-dot/Alpha-Trading-305.git
cd Alpha-Trading-305
cp .env.example .env
```

### 2. Backend Setup
```bash
python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python scripts/init_db.py
python -m uvicorn apps.api.main:app --reload --port 8000
```

### 3. Frontend Dashboard Setup
```bash
cd apps/dashboard
npm install
npm run dev
```
Navigate to `http://localhost:3000` in your browser.

---

## 🐳 Docker Deployment

To launch the full stack (API, Dashboard, Worker, PostgreSQL, Redis, Prometheus, Grafana):

```bash
docker compose up -d --build
```

- **Dashboard UI**: `http://localhost:3000`
- **FastAPI Documentation**: `http://localhost:8000/docs`
- **Prometheus Metrics**: `http://localhost:9090`
- **Grafana Dashboards**: `http://localhost:3001` (admin / admin)

---

## 📊 Dashboard Views (24 Institutional Modules)

| View | Route | Description |
| :--- | :--- | :--- |
| **Overview** | `/` | Portfolio NAV, equity curve, regime banner, consensus signals, and quick stats. |
| **Markets** | `/markets` | Multi-asset live view (Stocks, ETFs, Crypto, FX) with candle charts. |
| **Watchlists** | `/watchlists` | Real-time price tracking, conviction tags, and customized watchlist buckets. |
| **AI Research** | `/research` | Multi-agent debate console, thesis generation, and invalidation rules. |
| **AI Agents** | `/agents` | Individual agent metrics (Macro, Fund, Tech, News, Sent, Quant, Risk) & status. |
| **Consensus** | `/consensus` | Visual consensus matrix, disagreement metrics, and calibration weights. |
| **News Intel** | `/news` | Ingested headlines, source credibility scores, and sentiment catalyst impact. |
| **Economic Cal** | `/macro` | Macro calendar (CPI, Fed rates, GDP, NFP) and yield curve indicators. |
| **Quant Lab** | `/quant` | Technical indicators, factor models, correlation matrix, and volatility models. |
| **Strategies** | `/strategies` | Systematic rules catalog, AI-hybrid strategies, and performance summaries. |
| **Backtesting** | `/backtest` | Event-driven backtester with walk-forward testing and tear sheets. |
| **Paper Trading** | `/paper` | Real-time paper broker console, order ticket, position ledger, and PnL. |
| **Portfolio** | `/portfolio` | Allocation breakdown, risk attribution, and benchmark comparison. |
| **Risk Center** | `/risk` | Exposure monitors, VaR gauge, stress test simulator, and Emergency Halt. |
| **Learning Center**| `/learning` | Multi-horizon prediction logs, error classification, and Brier curves. |

### 2. Configure Real Provider Credentials
Credentials can be securely supplied either through environment variables (`.env`) or dynamically through the encrypted **Credentials Center** in the UI (`/credentials`):

| Provider | Environment Variable | Permissions / Environment |
| :--- | :--- | :--- |
| **OpenAI** | `OPENAI_API_KEY` | Model: `gpt-4o` (Research & Debate) |
| **Anthropic** | `ANTHROPIC_API_KEY` | Model: `claude-3-5-sonnet` (Adversarial Critique) |
| **Google Gemini** | `GEMINI_API_KEY` | Model: `gemini-1.5-pro` (Consensus Voting) |
| **DeepSeek** | `DEEPSEEK_API_KEY` | Model: `deepseek-chat` (Quantitative Reasoning) |
| **Telegram** | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Real-time Alerts & Operator Approvals |
| **Alpaca Paper** | `ALPACA_API_KEY`, `ALPACA_SECRET_KEY` | Paper Sandbox (`paper-api.alpaca.markets`) |
| **Binance Testnet** | `BINANCE_TESTNET_API_KEY`, `BINANCE_TESTNET_API_SECRET` | Spot Testnet (`testnet.binance.vision`) |

> **SECURITY INVARIANT**:
> All API credentials stored via the API/Dashboard are encrypted at rest using **AES-256-GCM**.
> Raw secrets are never printed in logs, never committed to Git, and never exposed to the client browser.
> `ENABLE_LIVE_EXECUTION=false` is strictly enforced.

| **Model Perf** | `/models` | Accuracy leaderboard, concept drift alerts, and strategy evaluation gates. |
| **Credentials** | `/settings/credentials` | AES-256-GCM encrypted vault for OpenAI, Anthropic, Binance, IBKR, etc. |
| **Connections** | `/settings/connections` | Interactive connection wizard with permission verification. |
| **n8n Automations**| `/integrations/n8n` | Webhook endpoints, payload templates, and automation triggers. |
| **LinkedIn Studio**| `/integrations/linkedin` | Research post drafting, fact-checking, and user approval workflow. |
| **Notifications** | `/notifications` | Routing rules for Telegram, Email, and Webhook alerts. |
| **System Health** | `/system` | Telemetry for Core, Database, Redis, AI Providers, and background workers. |
| **Audit Logs** | `/audit` | Immutable audit trail of system events, risk blocks, and order executions. |
| **Settings** | `/settings` | System preferences, dark theme configurations, and risk presets. |

---

## 🧪 Testing Suite

Run all automated unit, integration, risk, and backtest tests:

```bash
pytest tests/ -v
```

---

## 📜 Disclaimer
Alpha Trading 305 is an experimental quantitative research and simulation environment. Backtested and paper trading results are hypothetical and do not guarantee future performance. Never risk capital you cannot afford to lose.
