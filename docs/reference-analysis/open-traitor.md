# Reference Architecture Analysis: OpenTraitor

**Repository Name**: OpenTraitor (liljestk)  
**Repository URL**: https://github.com/liljestk/open-traitor  
**License**: MIT License  
**Analysis Date**: August 2026  

---

## 1. Architectural Overview
OpenTraitor provides an autonomous multi-asset trading engine with conversational control via Telegram, supporting both cryptocurrency (Coinbase) and equities (Interactive Brokers API). It features asynchronous trade lifecycle management, human-in-the-loop approvals, and risk guardrails.

```
Telegram User ◄──► Conversational Control Bot
                             │
                             ▼
Market Feeds ──► Multi-Agent Pipeline ──► Approval Gate ──► Broker Adapters (IBKR / Coinbase)
```

## 2. Dependencies
- Python 3.11+
- python-telegram-bot
- ib_insync (Interactive Brokers Python API)
- coinbase-advanced-py
- PostgreSQL & Redis

## 3. License & IP Classification
- **License**: MIT
- **Legal Reuse Status**: High conceptual value for asynchronous event dispatching, broker abstraction interfaces, and notification webhooks. Clean-room independent implementation.

## 4. Useful Modules & Concepts
- **Human-in-the-Loop Approval Gateway**: Requiring explicit user verification on high-impact trades or regime transitions before order submission.
- **Multi-Broker Interface Layer**: Abstract broker protocol (`BaseBroker`) defining uniform order submission, balance polling, and position reconciliation.

## 5. Dangerous Coupling & Weaknesses
- **State Coupling in Telegram Bot**: Business logic was embedded directly into Telegram callback handlers rather than routing through an independent REST/Event API.
- **Brittle IBKR Connection Handling**: TWS/Gateway socket disconnects caused unhandled event drops and stalled state synchronization.

## 6. What Alpha Trading 305 Implements & Improves
1. **Headless Decoupled Architecture**: All notifications (Telegram, Email, Webhooks, LinkedIn) consume from an independent asynchronous internal event bus.
2. **Resilient Broker Reconnection**: Automatic state reconciliation loops with idempotency keys on every order submission.
3. **Hard Paper-Trading Isolation**: Paper trading is isolated in memory and database, with live trading locked behind an immutable feature flag (`ENABLE_LIVE_EXECUTION=false`).
4. **Audit Trail Logging**: Every conversational command, webhook trigger, and risk decision is recorded in an immutable audit ledger.
