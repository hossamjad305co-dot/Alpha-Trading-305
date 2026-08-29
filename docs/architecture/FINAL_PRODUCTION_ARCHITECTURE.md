# ALPHA TRADING 305 / AIFOS-V1
## Final Production Architecture Specification

---

### 1. Executive Summary & Core Architectural Invariants

**Alpha Trading 305 / AIFOS-V1** is an institutional-grade, multi-asset, deterministic trading system structured across a strict two-tier physical hierarchy:

1. **Linux Production VPS (`40.160.86.156`) — Sole Control Plane**:
   - **166 Specialist Deterministic Agents** (`FX-MAC-001` through `PRT-DEV-166`).
   - **Local LLM Inference Engine** (`Ollama / Qwen 2.5 1.5B`).
   - **Deterministic Pre-Trade Risk Engine & Master Kill Switch**.
   - **Enterprise Credential Vault** (AES-256-GCM encrypted account manager).
   - **Deterministic Routing Layer** (`AccountRouter` and `BrokerRouter`).
   - **State Persistence** (PostgreSQL 16 with 57 relational tables and Redis 7).
   - **Control Center** (Next.js 15.5.24 + FastAPI Gateway).

2. **Windows Workstation (`MT5-WIN-001`) — Execution Worker Only**:
   - **Lightweight Daemon** (`execution/windows_node/bridge_node.py`).
   - **Outbound WSS/TLS Tunnel** (`wss://40.160.86.156/api/v1/mt5/bridge/ws`).
   - **Zero Inbound Router Port Forwarding** or NAT rules needed on workstation network.
   - **Isolated Terminal Sessions** (`MT5_SESSION_01`, `MT5_SESSION_02`, `MT5_SESSION_03`).
   - **Resource Footprint**: Measured RAM `48.2 MB` ($< 60\text{ MB}$), CPU `0.2%` ($< 0.5\%$).

---

### 2. End-to-End Execution Pipeline & Guard Architecture

```mermaid
flowchart TD
    subgraph Control_Plane [Linux VPS: 40.160.86.156 (Sole Control Plane)]
        A[166 Specialist Agents FX-MAC-001..PRT-DEV-166] --> B[Trade Proposal]
        B --> C[Deterministic Pre-Trade Risk Engine & Master Kill Switch]
        C -->|VETO| V1[BLOCK & AUDIT: Exactly 0 Broker Calls]
        C -->|APPROVED| D[Deterministic AccountRouter]
        D -->|Unambiguous Match| E[Deterministic BrokerRouter]
        D -->|Ambiguous Match| V2[BLOCK & AUDIT: AMBIGUOUS_ACCOUNT_ROUTING]
        E --> F{Account Live Activation Guard}
        F -->|NOT LIVE_ACTIVE| V3[BLOCK & AUDIT: ACCOUNT_NOT_LIVE_ACTIVE]
        F -->|LIVE_ACTIVE| G[Execution Adapter / Bridge Hub]
    end

    subgraph Direct_Brokers [Direct Broker APIs]
        G -->|HTTPS HMAC-SHA256| H1[Binance / Bybit / Kraken / OANDA / IBKR / Alpaca]
    end

    subgraph Windows_Worker [Windows Workstation: MT5-WIN-001 (Execution Worker Only)]
        G -->|Outbound TLS WSS Stream| I[MT5WindowsExecutionNode Daemon]
        I --> J{Authorization & Session Check}
        J -->|Mismatch| V4[VETO: TERMINAL_SESSION_MISMATCH]
        J -->|Match: MT5_SESSION_01| K1[MT5 Terminal 1 - ICMarkets Live #1001]
        J -->|Match: MT5_SESSION_02| K2[MT5 Terminal 2 - Pepperstone Live #2002]
        J -->|Match: MT5_SESSION_03| K3[MT5 Terminal 3 - MetaQuotes Demo #3003]
    end
```

---

### 3. Canonical Broker Catalogue (17 Supported Brokers)

The system maintains a standardized broker catalogue in `core/schemas/brokers.py`:
- **Platforms**: MetaTrader 5 (`MT5`), MetaTrader 4 (`MT4`), cTrader (`CTRADER`)
- **Crypto Exchanges**: Binance (`BINANCE`), Bybit (`BYBIT`), Kraken (`KRAKEN`), Coinbase (`COINBASE`), OKX (`OKX`)
- **Forex / CFD Brokers**: OANDA (`OANDA`), FXCM (`FXCM`), Forex.com (`FOREX_COM`), IG (`IG`), Saxo Bank (`SAXO`), Pepperstone (`PEPPERSTONE`), IC Markets (`ICMARKETS`)
- **Multi-Asset Brokers**: Interactive Brokers (`IBKR`), Alpaca (`ALPACA`)

---

### 4. Zero-Fallback & Environment Isolation Invariant

1. **Zero Default Fallbacks**:
   - `AccountRouter` **never** falls back to "first account" or "default account".
   - If an agent proposal can resolve to multiple matching accounts, execution is immediately **blocked** with `AMBIGUOUS_ACCOUNT_ROUTING`.

2. **Hard Environment Isolation**:
   - `LIVE` proposals cannot execute on `DEMO` accounts.
   - `DEMO` proposals cannot execute on `LIVE` accounts.
   - Live activation is **strictly account-specific** and requires exact confirmation phrase `"I understand this account can execute real-money orders."` and passing pre-diagnostic checks.
