# Alpha Trading 305 (AIFOS-V1) Master Architecture Document

**System Name**: Alpha Trading 305 / AI Financial Operating System Version 1 (AIFOS-V1)  
**Version**: 1.0.0-PROD  
**Author**: Lead Software & Systems Architect  
**Classification**: Proprietary Institutional Research & Execution Platform  

---

## 1. System Vision & Core Tenets

Alpha Trading 305 is an institutional-grade platform combining artificial intelligence, quantitative financial analytics, deterministic risk management, backtesting, paper trading, news intelligence, and continuous feedback learning.

### Core Architectural Axioms
1. **Zero-Trust AI Execution**: AI models (GPT-4o, Claude 3.5 Sonnet, Local LLMs) are research and advisory engines only. AI can NEVER directly submit orders to live brokers.
2. **Deterministic Risk Invariance**: The mathematical Risk Engine retains absolute veto power (`BLOCK`) and position sizing control (`REDUCE`). Risk limits cannot be overridden by AI confidence scores.
3. **Paper-Trading by Default**: All executions route to the in-memory/database paper broker. Live execution requires explicit configuration (`ENABLE_LIVE_EXECUTION=true`), credential validation, and active operator authorization.
4. **Clean-Room Modular Plugin Design**: All external interfaces (AI Providers, Market Feeds, News Sources, Broker Adapters, Notification Channels) are abstracted behind uniform interfaces.
5. **No Secret Ingress in Plaintext**: Credentials are encrypted at rest using AES-256-GCM and never logged, echoed, or included in LLM prompts.

---

## 2. High-Level System Architecture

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

## 3. Subsystem Breakdown

### 3.1 Data Subsystem
- **Multi-Asset Ingestion**: Supports Stocks, ETFs, Crypto, and FX.
- **Data Quality Gates**:
  - `Staleness Detector`: Flags ticks older than max threshold.
  - `Outlier / Bad-Tick Filter`: Flags price spikes > 5 standard deviations from rolling EMA without volume confirmation.
  - `Deduplication Engine`: SHA-256 fingerprinting for news and market records.

### 3.2 AI & Research Subsystem
Ten specialized agents provide domain-specific insights with guaranteed JSON schema output:
1. `Macro Analyst`: Economic indicators, yield curve, interest rates, inflation.
2. `Fundamental Analyst`: Financial statements, valuations, revenue growth, DCF.
3. `Technical Analyst`: Multi-timeframe trend, momentum, support/resistance, oscillators.
4. `News Analyst`: Entity extraction, headline impact, catalyst timelines.
5. `Sentiment Analyst`: Market sentiment, social indices, order book pressure.
6. `Quant Analyst`: Statistical arbitrage, z-scores, factor exposures.
7. `AI Risk Analyst`: Pre-trade tail-risk identification and scenario stress.
8. `Research Manager`: Coordinates debate, flags contradictions, requests revisions.
9. `Trader / Decision Agent`: Synthesizes debate into concrete trade proposal.
10. `Portfolio Manager`: Manages portfolio-wide capital allocation.

### 3.3 Consensus Engine
Computes a mathematically sound weighted conviction score:
$$W_i = \alpha \cdot \text{Accuracy}_i + \beta \cdot (1 - \text{Brier}_i) + \gamma \cdot \text{RegimeCompatibility}_i + \delta \cdot \text{EvidenceScore}_i$$
$$\text{Consensus Score} = \frac{\sum_{i=1}^N W_i \cdot \text{Score}_i}{\sum_{i=1}^N W_i}$$

### 3.4 Deterministic Risk Engine
Evaluates proposals against 8 invariant risk vectors:
1. Max Single Asset Exposure (e.g., <= 10% of portfolio)
2. Max Sector / Crypto Exposure (e.g., <= 25% total crypto)
3. Maximum Correlated Exposure (Sum of assets with correlation > 0.75 <= 35%)
4. Volatility-Adjusted Position Sizing
5. Daily Max Loss Limit (Emergency circuit breaker triggers at -3%)
6. Peak-to-Trough Drawdown Limit (Trading halts at -10%)
7. Liquidity / ADV Limit (Order size <= 2% of 20-day Average Daily Volume)
8. Trading Frequency Throttling (Prevents agent overtrading)

### 3.5 Execution & Paper Broker
- Simulates realistic fill dynamics, bid-ask spreads, and market impact models.
- Tracks cash, margin, positions, unrealized PnL, realized PnL, and equity curves.
- Full ledger auditability with timestamped order state changes: `PENDING` -> `FILLED` / `REJECTED` / `CANCELLED`.

### 3.6 Learning & Model Evaluation Engine
- Compares agent recommendations against forward asset returns at 1h, 4h, 24h, and 7d.
- Automatically adjusts agent historical accuracy weights.
- Enforces strict promotion hurdles before any strategy parameter modification is accepted.

---

## 4. Security, Credentials & RBAC Architecture
- **Secret Vault**: Master key derived using Argon2id / PBKDF2; keys stored encrypted using AES-256-GCM with unique 96-bit initialization vectors (IV) and authentication tags.
- **Masked Credentials**: APIs return only masked identifiers (e.g. `sk-...4a9f`) to the UI.
- **Role-Based Access Control**:
  - `Admin`: Full configuration, credential management, system settings.
  - `Analyst`: Research execution, backtesting, quant exploration, reports.
  - `Trader`: Paper order submission, strategy management.
  - `Viewer`: Read-only dashboard access.
