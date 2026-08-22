<USER_REQUEST>
# MASTER BUILD PROMPT

## Project: Alpha Trading 305

You are the lead software architect, senior Python engineer, AI systems engineer, quantitative-finance engineer, DevOps engineer, security engineer, UI/UX engineer, and GitHub repository maintainer for this project.

Your task is to BUILD a completely new, independent project called:

**Alpha Trading 305**

The project must be created locally, fully implemented, tested, documented, containerized, and pushed to a NEW PRIVATE GitHub repository named exactly:

**Alpha-Trading-305**

Do NOT simply copy one existing repository.

You must study the following open-source projects as architectural references, extract useful ideas/components where legally permitted, and build a clean new system with its own architecture:

1. TradingAgents
   https://github.com/SboTeaman/trading-agents

2. LLM-Auto-Trader
   https://github.com/Erfaniaa/LLM-Auto-Trader

3. OpenTraitor
   https://github.com/liljestk/open-traitor

4. RLAIF Trader
   https://github.com/zd87pl/rlaif-trader

5. LLM Trader
   https://github.com/qrak/LLM_trader

6. DeepTrade
   https://github.com/AliKelDev/levkila-trade

7. n8n Trading Bot
   https://github.com/jacobfranco/n8n-trading-bot

IMPORTANT:
Before using code from any repository, inspect its LICENSE and determine whether reuse is legally permitted.

Do NOT blindly copy GPL/AGPL/other restrictive code into a differently licensed project.

If code cannot safely be reused, implement an independent clean-room equivalent based only on publicly observable architecture/concepts.

Maintain a THIRD_PARTY_NOTICES.md file containing:

* repository name
* repository URL
* license
* components/ideas used
* attribution requirements
* modifications if applicable

The new project must remain clearly distinguishable as an independent project.

---

# 1. PRIMARY OBJECTIVE

Build Alpha Trading 305 as an AI-powered financial research, quantitative analysis, portfolio simulation, backtesting, paper-trading, risk-management, news-intelligence, and monitoring platform.

The system must support:

* Stocks
* ETFs
* Crypto
* FX-ready architecture
* Macro-economic data
* Financial news
* Fundamental analysis
* Technical analysis
* Quantitative analysis
* Sentiment analysis
* Multiple LLM providers
* Multi-agent research
* Consensus decision making
* Risk management
* Backtesting
* Walk-forward testing
* Paper trading
* Portfolio tracking
* Model performance tracking
* Learning from historical decisions
* Error analysis
* Market-regime detection
* Strategy evaluation
* Dashboard
* Credential management
* n8n integration
* Telegram/email notification architecture
* LinkedIn integration architecture
* Audit logs
* Monitoring
* Docker deployment
* VPS deployment readiness

The system must NOT assume that any API credentials exist.

The user will add credentials later through the dashboard.

---

# 2. CRITICAL SAFETY / EXECUTION ARCHITECTURE

The system must NOT directly expose exchange/broker credentials to LLM agents.

Use this architecture:

LLM
↓
Structured Decision
↓
Validation
↓
Consensus
↓
Deterministic Risk Engine
↓
Execution Policy
↓
Paper Broker by default

Real-money execution must be DISABLED by default.

Create a feature flag:

ENABLE_LIVE_EXECUTION=false

The system must refuse live execution unless:

* explicitly enabled
* required credentials exist
* account connection is validated
* risk configuration exists
* execution policy permits it
* audit logging is active

For v1, prioritize paper trading and simulation.

Never implement withdrawal functionality.

Never allow an AI agent to directly access API secrets.

---

# 3. HIGH LEVEL ARCHITECTURE

Build:

```
                ALPHA TRADING 305
                        |
         +--------------+--------------+
         |              |              |
      DATA           AI/RESEARCH     EXECUTION
         |              |              |
    Market Data      Multi-Agent      Paper Broker
    News             GPT              Broker Adapter
    Macro            Claude           Portfolio
    Fundamentals     Quant             Reconciliation
         |              |
         +------+-------+
                |
          CONSENSUS ENGINE
                |
           RISK ENGINE
                |
      +---------+---------+
      |                   |
  BACKTEST            PAPER TRADE
      |                   |
      +---------+---------+
                |
         PERFORMANCE ENGINE
                |
          LEARNING ENGINE
                |
          MODEL EVALUATION
                |
          DASHBOARD/API
```

---

# 4. TECHNOLOGY STACK

Use a modern stable stack.

Backend:

* Python 3.12+
* FastAPI
* Pydantic
* SQLAlchemy
* Alembic
* PostgreSQL
* Redis
* Celery or an appropriate async job/queue architecture
* pytest

AI:

* provider abstraction
* OpenAI-compatible provider
* Anthropic provider
* future provider plugins
* structured outputs
* tool calling
* model routing
* prompt versioning
* evaluation

Agents:

* use LangGraph or an equivalent robust stateful orchestration architecture where appropriate
* do not tightly couple the entire system to one LLM provider

Frontend:

* Next.js
* TypeScript
* Tailwind CSS
* shadcn/ui or equivalent high-quality component system
* responsive design
* dark/light theme

Infrastructure:

* Docker
* Docker Compose
* PostgreSQL
* Redis
* Nginx or equivalent reverse proxy
* Prometheus
* Grafana
* centralized application logging
* health checks

Automation:

* n8n integration

---

# 5. REPOSITORY STRUCTURE

Create:

alpha-trading-305/
│
├── apps/
│   ├── api/
│   ├── worker/
│   └── dashboard/
│
├── core/
│   ├── domain/
│   ├── schemas/
│   ├── events/
│   ├── config/
│   ├── permissions/
│   └── logging/
│
├── agents/
│   ├── base/
│   ├── macro/
│   ├── fundamental/
│   ├── technical/
│   ├── news/
│   ├── sentiment/
│   ├── quant/
│   ├── researcher/
│   ├── trader/
│   ├── portfolio/
│   └── risk/
│
├── ai/
│   ├── providers/
│   │   ├── openai/
│   │   ├── anthropic/
│   │   └── compatible/
│   ├── routing/
│   ├── prompts/
│   ├── structured_output/
│   ├── memory/
│   └── evaluation/
│
├── data/
│   ├── market/
│   ├── news/
│   ├── macro/
│   ├── fundamentals/
│   ├── sentiment/
│   ├── normalization/
│   ├── validation/
│   └── quality/
│
├── quant/
│   ├── indicators/
│   ├── statistics/
│   ├── factors/
│   ├── signals/
│   ├── volatility/
│   ├── regimes/
│   └── portfolio/
│
├── backtesting/
│   ├── engine/
│   ├── strategies/
│   ├── execution_model/
│   ├── costs/
│   ├── metrics/
│   ├── walk_forward/
│   └── reports/
│
├── risk/
│   ├── limits/
│   ├── exposure/
│   ├── correlation/
│   ├── drawdown/
│   ├── position_sizing/
│   ├── stress/
│   ├── circuit_breaker/
│   └── approval/
│
├── execution/
│   ├── interfaces/
│   ├── paper/
│   ├── brokers/
│   ├── exchanges/
│   └── reconciliation/
│
├── portfolio/
│   ├── positions/
│   ├── orders/
│   ├── valuations/
│   ├── snapshots/
│   └── performance/
│
├── learning/
│   ├── outcomes/
│   ├── errors/
│   ├── agent_performance/
│   ├── strategy_performance/
│   ├── calibration/
│   ├── drift/
│   └── model_selection/
│
├── integrations/
│   ├── n8n/
│   ├── linkedin/
│   ├── telegram/
│   ├── email/
│   └── webhooks/
│
├── workflows/
│   ├── ingestion/
│   ├── research/
│   ├── evaluation/
│   ├── paper_trading/
│   └── reporting/
│
├── infrastructure/
│   ├── docker/
│   ├── postgres/
│   ├── redis/
│   ├── monitoring/
│   └── nginx/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   ├── backtest/
│   └── evaluation/
│
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── deployment/
│   ├── strategies/
│   └── decisions/
│
├── scripts/
│
├── docker-compose.yml
├── docker-compose.prod.yml
├── .env.example
├── .gitignore
├── README.md
├── SECURITY.md
├── CONTRIBUTING.md
├── CHANGELOG.md
├── THIRD_PARTY_NOTICES.md
└── LICENSE

---

# 6. DASHBOARD

Build a professional web application.

The dashboard is the main control center.

Pages:

1. Overview
2. Market
3. Watchlists
4. AI Research
5. AI Agents
6. Consensus
7. News Intelligence
8. Economic Calendar
9. Quant
10. Strategies
11. Backtesting
12. Paper Trading
13. Portfolio
14. Risk Center
15. Learning Center
16. Model Performance
17. Credentials
18. Integrations
19. n8n
20. LinkedIn
21. Notifications
22. System Health
23. Audit Logs
24. Settings

---

# 7. CREDENTIALS CENTER

Create a secure page:

/settings/credentials

The UI must allow the user to add later:

AI:

* OpenAI
* Anthropic
* future providers

Market data:

* provider API keys

Crypto:

* Binance
* Coinbase
* other adapters

Broker:

* Interactive Brokers
* future brokers

News:

* news provider keys

Social:

* LinkedIn OAuth

Notifications:

* Telegram
* email

n8n:

* webhook URL
* API configuration

Important:

NEVER store raw secrets in PostgreSQL.

Use a secret-management abstraction.

For development:

* encrypted secret storage

For production:

* support environment variables / Docker secrets / external secret manager.

The UI must display:

* Connected
* Not connected
* Last validated
* Permissions
* Provider
* Account type
* Paper/live status

Never display the full secret.

---

# 8. ACCOUNT CONNECTION WIZARD

Create:

/settings/connections

Each provider gets:

Connect
↓
Authenticate
↓
Validate
↓
Check permissions
↓
Store encrypted credential reference
↓
Show status

For exchanges/brokers:

Display:

* account identifier masked
* paper/live
* permissions
* balances only when explicitly authorized
* connection health

Never enable withdrawal permissions.

---

# 9. AI AGENT SYSTEM

Implement agents:

Macro Analyst
Fundamental Analyst
Technical Analyst
News Analyst
Sentiment Analyst
Quant Analyst
Risk Analyst
Research Manager
Trader/Decision Agent
Portfolio Manager

Each agent must return structured output:

{
"agent": "...",
"asset": "...",
"timestamp": "...",
"thesis": "...",
"bull_case": "...",
"bear_case": "...",
"evidence": [],
"score": 0,
"confidence": 0,
"risk_flags": [],
"invalidation_conditions": []
}

Do not allow free-form AI responses to directly trigger execution.

---

# 10. MULTI-AGENT DEBATE

Implement:

Independent analysis
↓
Cross-agent review
↓
Contradiction detection
↓
Research manager
↓
Consensus

The system must preserve:

* original outputs
* revisions
* disagreements
* final decision
* reasoning metadata
* timestamps
* model/version

---

# 11. CONSENSUS ENGINE

Do not use a naive average.

Consider:

* agent historical accuracy
* confidence calibration
* market regime
* evidence quality
* agreement
* disagreement
* data freshness

Example:

GPT: 78
Claude: 82
Quant: 74
Macro: 69
Technical: 76
Fundamental: 88
News: 81

Then calculate a weighted consensus.

Weights must be configurable and later learnable.

---

# 12. RISK ENGINE

Implement deterministic rules:

* max position size
* max portfolio exposure
* max sector exposure
* max crypto exposure
* max correlated exposure
* max drawdown
* volatility limits
* liquidity checks
* trading frequency limits
* strategy limits
* daily loss limit
* emergency circuit breaker

Risk can return:

APPROVE
REDUCE
BLOCK

The AI cannot override Risk.

---

# 13. BACKTESTING

Support:

* historical candles
* transaction costs
* spread
* slippage
* latency simulation
* position sizing
* portfolio constraints
* stop/exit rules

Metrics:

* total return
* CAGR
* volatility
* Sharpe
* Sortino
* max drawdown
* win rate
* profit factor
* turnover
* exposure
* tail risk

Support:

* in-sample
* out-of-sample
* walk-forward

Detect/warn about:

* look-ahead bias
* data leakage
* survivorship bias
* overfitting

---

# 14. PAPER TRADING

Paper Trading is the default.

Implement:

Paper Broker
Paper Portfolio
Paper Orders
Paper Positions
Trade Ledger
Performance

The dashboard must clearly show:

PAPER MODE

Do not confuse paper results with live performance.

---

# 15. LEARNING ENGINE

Implement a feedback loop:

Prediction
↓
Decision
↓
Outcome
↓
Error analysis
↓
Error classification
↓
Performance database
↓
Evaluation dataset
↓
Candidate improvement
↓
Backtest
↓
Out-of-sample test
↓
Paper validation

The learning system must NEVER automatically modify production strategy without passing evaluation gates.

Track:

* agent accuracy
* Brier/calibration metrics where applicable
* false positives
* false negatives
* strategy performance
* regime performance
* confidence vs actual outcomes
* model drift

---

# 16. MARKET REGIME ENGINE

Implement regime detection.

Initial regimes:

* bull
* bear
* sideways
* high volatility
* low volatility
* risk-on
* risk-off

The regime engine can later influence:

* strategy selection
* agent weights
* risk limits

---

# 17. NEWS INTELLIGENCE

Build:

News ingestion
↓
Deduplication
↓
Source reliability
↓
Entity extraction
↓
Event classification
↓
Sentiment
↓
Impact estimation
↓
AI research
↓
Market correlation analysis

Store source and timestamp for every claim.

Never let an AI agent fabricate a news source.

---

# 18. DATA QUALITY

Every data record must contain:

* source
* timestamp
* ingestion timestamp
* symbol/entity
* provider
* quality status

Implement checks for:

* stale data
* missing data
* duplicate data
* invalid prices
* timestamp problems
* provider outages

---

# 19. OBSERVABILITY

Implement:

* health endpoints
* structured logs
* metrics
* traces where practical
* Prometheus
* Grafana
* Langfuse or equivalent LLM tracing

Dashboard should show:

API health
Database health
Redis health
Data feeds
AI providers
n8n
worker status
job queues
failed jobs
last successful ingestion

---

# 20. N8N INTEGRATION

Do not make n8n the core business logic.

n8n is the automation layer.

Create webhook endpoints:

/webhooks/news
/webhooks/research
/webhooks/daily-report
/webhooks/alert
/webhooks/paper-trading

Provide example n8n workflows in:

workflows/n8n/

---

# 21. LINKEDIN

Build LinkedIn integration as a plugin.

Capabilities:

* generate financial research post
* create draft
* fact check
* user approval
* publish only after explicit authorization

Do not automatically publish financial advice without user review.

---

# 22. NOTIFICATIONS

Implement notification abstraction:

Telegram
Email
Webhook

Examples:

* high-impact news
* risk breach
* model failure
* data outage
* paper-trade execution
* drawdown alert
* daily report

---

# 23. SECURITY

Implement:

* JWT/session authentication
* password hashing
* RBAC
* encrypted secrets
* CSRF protection where applicable
* secure cookies
* rate limiting
* audit logs
* API authentication
* input validation
* secure headers
* least privilege

Never commit:

.env
API keys
private keys
tokens
cookies
credentials

Add secret scanning to CI.

---

# 24. CI/CD

Create GitHub Actions:

* lint
* type check
* unit tests
* integration tests
* security checks
* build Docker images

Do not deploy if tests fail.

---

# 25. TESTING REQUIREMENTS

Every major module needs tests.

Minimum:

* unit tests
* integration tests
* API tests
* database tests
* risk engine tests
* backtesting tests
* paper broker tests
* credential encryption tests
* permission tests

Especially test:

"If AI returns malicious/invalid output, the system must not execute it."

---

# 26. DOCUMENTATION

README must explain:

* what Alpha Trading 305 is
* architecture
* setup
* Docker
* local development
* environment variables
* credentials
* adding providers
* adding agents
* adding strategies
* running backtests
* paper trading
* deployment
* security

Create architecture diagrams in docs.

---

# 27. ENVIRONMENT VARIABLES

Create .env.example only.

Example:

OPENAI_API_KEY=
ANTHROPIC_API_KEY=

DATABASE_URL=
REDIS_URL=

NEWS_API_KEY=

BINANCE_API_KEY=
BINANCE_API_SECRET=

IBKR_...

LINKEDIN_CLIENT_ID=
LINKEDIN_CLIENT_SECRET=

TELEGRAM_BOT_TOKEN=

ENABLE_LIVE_EXECUTION=false

Never place real credentials in source control.

---

# 28. PROVIDER PLUGIN SYSTEM

Make all external providers replaceable.

Interface examples:

AIProvider
MarketDataProvider
NewsProvider
BrokerProvider
NotificationProvider
SocialProvider

This allows future integrations without rewriting the core.

---

# 29. CODE QUALITY

Use:

* type hints
* docstrings for public interfaces
* small modules
* dependency injection
* configuration management
* clear domain models
* error handling
* retries
* timeouts
* idempotency

Do not create giant files.

Do not create one giant agent.py.

---

# 30. DEVELOPMENT ORDER

Do not try to implement everything at once.

Build in this exact sequence:

PHASE 1:
Repository + architecture + Docker

PHASE 2:
PostgreSQL + Redis + FastAPI

PHASE 3:
Dashboard shell

PHASE 4:
Credentials Center

PHASE 5:
Market data

PHASE 6:
News

PHASE 7:
AI provider abstraction

PHASE 8:
Macro/Fundamental/Technical/News agents

PHASE 9:
Quant engine

PHASE 10:
Consensus

PHASE 11:
Risk

PHASE 12:
Backtesting

PHASE 13:
Paper trading

PHASE 14:
Learning engine

PHASE 15:
Monitoring

PHASE 16:
n8n

PHASE 17:
LinkedIn

PHASE 18:
Production hardening

---

# 31. GITHUB

Create a new PRIVATE repository:

Alpha-Trading-305

Do not make it public.

Initialize git.

Create the repository using the authenticated GitHub CLI or available GitHub tooling.

Push:

main

and

develop

Protect main if possible.

Do not expose secrets.

---

# 32. README BADGES / STATUS

Add:

* build status
* tests
* Python version
* Docker status

Do not claim:

"profitable"

"guaranteed returns"

"production trading"

unless independently demonstrated.

---

# 33. INITIAL USER EXPERIENCE

When the user opens the website for the first time:

Welcome to Alpha Trading 305

System Status:
● Core Online
● Database Online
● AI Not Connected
● Market Data Not Connected
● News Not Connected
● Broker Not Connected

Then buttons:

Connect OpenAI
Connect Anthropic
Connect Market Data
Connect News
Connect Exchange/Broker
Connect Telegram
Connect LinkedIn

The user can configure accounts later.

---

# 34. DASHBOARD DESIGN

Make it look like a serious institutional research terminal.

Dark professional interface.

Left navigation:

Overview
Markets
Research
AI Agents
News
Quant
Strategies
Backtesting
Paper Trading
Portfolio
Risk
Learning
Models
Credentials
Integrations
n8n
System
Settings

Top bar:

System status
Market regime
Data status
AI status
Paper mode

Main overview:

Portfolio
Watchlist
Signals
News
AI consensus
Risk
Model performance

---

# 35. IMPORTANT PRODUCT PRINCIPLE

Alpha Trading 305 is NOT:

"ChatGPT trading bot."

It is:

"AI Financial Research and Quantitative Decision Platform."

AI is one component.

The deterministic systems must protect the AI.

---

# 36. IMPLEMENTATION RULE

Do not stop after generating architecture.

Actually create:

* directories
* files
* code
* database migrations
* Docker Compose
* API
* frontend
* tests
* documentation
* .env.example
* CI
* GitHub Actions

Run the tests.

Fix errors.

Build Docker containers.

Run the application.

Verify:

Frontend → API → Database

Then verify:

API → AI abstraction

Then verify:

Data → Agent → Consensus → Risk → Paper

Only after successful verification, push to GitHub.

---

# 37. FINAL ACCEPTANCE TEST

Before declaring the project complete, demonstrate locally:

1. Dashboard loads.
2. Login works.
3. Credentials page works without storing plaintext secrets.
4. PostgreSQL works.
5. Redis works.
6. n8n integration works.
7. Market data can be mocked.
8. News can be mocked.
9. GPT provider can be mocked.
10. Claude provider can be mocked.
11. Agents return structured outputs.
12. Consensus works.
13. Risk engine can BLOCK a decision.
14. Backtesting works.
15. Paper trading works.
16. Learning records outcomes.
17. Model performance is visible.
18. System health is visible.
19. Audit logs work.
20. Docker Compose starts successfully.
21. All tests pass.
22. No secrets are present in Git.
23. Repository is PRIVATE.
24. README contains complete setup instructions.

---

# 38. DO NOT DO THESE THINGS

Do not:

* hardcode API keys
* commit credentials
* give LLMs unrestricted database access
* allow LLMs to bypass risk
* enable live trading by default
* implement withdrawals
* claim guaranteed profit
* copy repositories blindly
* ignore licenses
* use fake market data as real data
* claim backtest results are live results
* train models directly on future data
* use look-ahead data
* hide errors

---

# 39. FIRST TASK

Start by inspecting all seven reference repositories.

For each create:

docs/reference-analysis/<project>.md

Record:

* architecture
* dependencies
* license
* useful modules
* reusable code
* concepts to reimplement
* dangerous coupling
* weaknesses
* what AIFOS should improve

Then create:

docs/architecture/AIFOS-V1.md

Then create the repository skeleton.

Then implement Phase 1.

Do not wait for further instructions.

Continue automatically through the phases as long as the environment and credentials available to you permit it.

If an external credential is missing:

* create a clean provider interface
* create a mock provider
* document exactly what credential will be required later
* continue building

The user will add real credentials later.

---

# 40. DEFINITION OF DONE

The task is NOT done when files are generated.

It is done when:

* the application runs
* Docker works
* frontend works
* backend works
* database works
* tests pass
* mock AI providers work
* mock market data works
* paper trading works
* credentials UI exists
* integrations are modular
* security baseline exists
* documentation exists
* GitHub repository exists
* repository is PRIVATE
* code is pushed
* no secrets are committed

At the end, report:

1. GitHub repository URL
2. commit hash
3. current branch
4. services running
5. Docker status
6. test results
7. implemented modules
8. missing credentials
9. next recommended development phase

Proceed with implementation now.

</USER_REQUEST>
<ADDITIONAL_METADATA>
The current local time is: 2026-08-21T20:25:26+03:00.
</ADDITIONAL_METADATA>
<USER_SETTINGS_CHANGE>
The user changed setting `Model Selection` from None to Gemini 3.7 Flash (High). No need to comment on this change if the user doesn't ask about it. If reporting what model you are, please use a human readable name instead of the exact string.
</USER_SETTINGS_CHANGE>