# Changelog

All notable changes to **Alpha Trading 305** will be documented in this file.

## [1.0.0] - 2026-08-21
### Initial Release (AIFOS-V1)
- **Core Architecture**:
  - FastAPI asynchronous backend with SQLAlchemy 2.0 and Redis.
  - AES-256-GCM encrypted secret vault for zero-trust credential storage.
  - Asynchronous event bus with structured JSON logging and audit trails.
- **AI & Multi-Agent Debate**:
  - 10 specialized agent roles (Macro, Fundamental, Technical, News, Sentiment, Quant, Risk, Researcher, Trader, Portfolio).
  - Multi-provider abstraction supporting OpenAI, Anthropic, Custom/Compatible, and deterministic Mock providers.
  - Strict Pydantic JSON schema output verification.
- **Quantitative & Consensus Engine**:
  - Vectorized technical indicator library (SMA, EMA, RSI, MACD, Bollinger, ATR, SuperTrend, Ichimoku).
  - Market regime detection (Bull, Bear, Sideways, High Vol, Low Vol, Risk-On, Risk-Off).
  - Accuracy and calibration-weighted consensus calculation.
- **Deterministic Risk Engine**:
  - Invariant safety checks: single-asset limit, sector/crypto limit, drawdown circuit breaker, volatility sizing.
  - Non-overridable 3-state output (`APPROVE`, `REDUCE`, `BLOCK`).
- **Backtesting & Paper Trading**:
  - Event-driven backtesting engine with walk-forward testing, slippage, and transaction cost modeling.
  - Full in-memory and database-backed Paper Broker with order matching, margin ledger, and PnL tracking.
- **Learning & Drift Engine**:
  - Multi-horizon prediction tracking (1h, 4h, 24h, 7d) with Brier score calibration.
  - Automated error taxonomy classification (`FALSE_POSITIVE`, `FALSE_NEGATIVE`, `REGIME_MISMATCH`, etc.).
- **Integrations**:
  - n8n webhook suite (`/api/v1/webhooks/*`) with importable workflow templates.
  - LinkedIn post generation & fact-checking plugin (explicit human approval required).
  - Telegram and Email notification adapters.
- **Frontend Dashboard**:
  - Next.js 15 institutional dark terminal covering all 24 views (Markets, AI Debate, Consensus, Risk Center, Paper Trading, Credentials Vault, System Health, Audit Logs, etc.).
- **Infrastructure**:
  - Multi-container Docker Compose with PostgreSQL, Redis, Prometheus, Grafana, and Nginx.
  - GitHub Actions CI pipeline.
