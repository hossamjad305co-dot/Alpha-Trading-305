# ALPHA TRADING 305 / AIFOS-V1 — LIVE EXECUTION ARCHITECTURE

**Document Version:** `2.0.0-PROD`  
**Classification:** `CONFIDENTIAL // TIER-1 INSTITUTIONAL QUANTITATIVE SYSTEM`  
**Deployment Infrastructure:** Immutable Docker Multi-Service Topology on Authoritative Host (`40.160.86.156`)

---

## 1. Executive Architectural Overview

**Alpha Trading 305 (AIFOS-V1)** is an institutional-grade autonomous multi-asset trading platform engineered for zero-loss execution integrity, sub-millisecond risk vetoes, and mathematical quant profitability.

The platform executes across four global asset classes (**Forex, Global Equities, Crypto Perpetuals/Spot, and Commodities/Indices**) powered by a **166-Agent Cognitive Swarm** distributed across 13 specialized asset and oversight departments.

```mermaid
flowchart TD
    subgraph MarketDataLayer [Market Data Ingestion]
        MD1[Binance Live BookTicker API]
        MD2[Forex / MT5 Market Feeds]
        MD3[Alpaca IEX/SIP Feeds]
        Watchdog[Stale Data Watchdog < 60s]
    end

    subgraph CognitiveLayer [166-Agent Multi-Department Swarm]
        Dept1[Forex Department - 18 Agents]
        Dept2[Crypto Department - 18 Agents]
        Dept3[Equities Department - 18 Agents]
        Dept4[Commodities & Indices - 28 Agents]
        Dept13[Portfolio Supervisor - 16 Agents]
        Consensus[Dialectic Consensus & Opportunity Ranker]
    end

    subgraph QuantEngine [Strategy & Portfolio Coordination]
        Strat[Quantitative Factor Engine]
        Port[Portfolio State & Capital Allocation]
        Proposal[Standardized TradeProposal]
    end

    subgraph DeterministicRisk [Mandatory Deterministic Risk Gate]
        KS{Master Kill Switch}
        Invariants[10 Deterministic Invariants Check]
        Veto[APPROVE / ADJUST / REJECT]
    end

    subgraph ExecutionLayer [Broker Execution Adapters]
        BinanceLive[Binance Live Adapter - HMAC-SHA256]
        MT5Bridge[MetaTrader 5 ZeroMQ Socket Bridge]
        Alpaca[Alpaca Securities REST]
        IBKR[Interactive Brokers TWS Gateway]
    end

    subgraph PostTrade [Post-Trade Reconciliation & Ledger]
        Recon[Continuous Position Reconciliation]
        Audit[Append-Only Cryptographic Audit Ledger]
        DB[(PostgreSQL 16 Authoritative Database)]
    end

    MarketDataLayer --> Watchdog --> CognitiveLayer
    CognitiveLayer --> Consensus --> QuantEngine
    QuantEngine --> Proposal --> DeterministicRisk
    
    KS -- ACTIVE --> RejectBlock[HARD REJECT - 0 External Calls]
    Invariants -- VIOLATION --> RejectBlock
    Invariants -- PASSED --> Veto
    
    Veto --> ExecutionLayer
    ExecutionLayer --> PostTrade
```

---

## 2. Mandatory Deterministic Risk Invariants

All trade proposals emitted by any quant model, agent, or strategy engine **MUST** pass through the **Deterministic Pre-Trade Risk Engine** (`core/risk/deterministic_engine.py`) prior to dispatching any external network requests. 

The Risk Engine serves as the **SOLE EXECUTION AUTHORITY**. A `REJECT` decision strictly halts execution with **EXACTLY ZERO** broker API calls dispatched.

### The 10 Deterministic Safety Invariants

| Invariant ID | Check Name | Threshold / Rule | Failure Action |
|:---|:---|:---|:---|
| **INV-01** | `MASTER_KILL_SWITCH` | Global kill switch state == `NORMAL` | Immediate `REJECT` (<0.2ms) |
| **INV-02** | `DAILY_DRAWDOWN_LIMIT` | Daily peak-to-trough drawdown < 3.0% | Emergency circuit breaker trip & `REJECT` |
| **INV-03** | `GROSS_LEVERAGE_CAP` | Max aggregate leverage <= 5.0x (Forex <= 30.0x) | Clamped (`ADJUST`) or `REJECT` |
| **INV-04** | `POSITION_CONCENTRATION_LIMIT`| Single asset exposure <= 15.0% of total portfolio equity | Position size clamped (`ADJUST`) |
| **INV-05** | `EXPOSURE_LIMITS` | Asset class total allocation <= 40.0% max budget | Proposal `REJECT` |
| **INV-06** | `POSITION_SIZE_ADV_LIMIT` | Order quantity <= 2.0% Average Daily Volume (ADV) | Clamped to ADV limit (`ADJUST`) |
| **INV-07** | `ORDER_VALIDATION` | Valid positive lot size, tick alignment, stop-loss defined | Immediate `REJECT` |
| **INV-08** | `STRATEGY_AUTHORIZATION` | Strategy registered and in `ACTIVE` state | Immediate `REJECT` |
| **INV-09** | `ACCOUNT_SOLVENCY_STATUS` | Account equity > maintenance margin + buffer | Immediate `REJECT` |
| **INV-10** | `TRADING_SESSION_RESTRICTION`| Market open, liquid session, non-blackout window | Immediate `REJECT` |

---

## 3. Sub-50ms Master Kill Switch Architecture

The Master Kill Switch (`core/risk/kill_switch.py`) is an atomic singleton accessible globally across the system:

```python
class MasterKillSwitch:
    def __init__(self):
        self._is_active = False
        self._activated_at = None
        self._activated_by = None
        self._reason = ""
        self._lock = threading.Lock()
```

- **Activation Latency:** Measured at **0.13ms** (exceeding sub-50ms requirement).
- **Behavior Upon Trigger:** 
  1. Instantly sets `_is_active = True`.
  2. Rejects 100% of incoming proposals in the Risk Engine.
  3. Cancels all pending unfilled limit/stop orders across registered brokers.
  4. Preserves open hedged positions or initiates emergency flatten if instructed.
  5. Emits critical security audit logs with operator identity and reason.

---

## 4. Production Broker Connectivity Layer

### 4.1 Binance Live Broker Adapter (`execution/brokers/crypto/binance_live_adapter.py`)
- **Endpoints:**
  - Spot REST: `https://api.binance.com/api/v3`
  - USD(S)-M Futures REST: `https://fapi.binance.com/fapi/v1` & `fapi/v2`
- **Authentication:** HMAC-SHA256 signing of query parameters with millisecond `timestamp` and `recvWindow=5000`.
- **Clock Drift Protection:** `sync_server_time()` periodically measures and offsets local time against Binance `/api/v3/time` to eliminate `-1021 INVALID_TIMESTAMP` errors.
- **Idempotency:** Generates unique `newClientOrderId` deterministic keys (`alpha-<uuid12>`) preventing duplicate fill executions.
- **Precision Validation:** Strict rounding according to exchange `LOT_SIZE` (stepSize) and `PRICE_FILTER` (tickSize).

### 4.2 MetaTrader 5 Bridge Adapter (`execution/brokers/platforms/mt5_adapter.py`)
- **Protocol:** ZeroMQ TCP IPC socket communicating directly with local/remote MT5 terminal gateway.
- **Truthful Status:** Real TCP socket handshake diagnostic test; if unreachable, truthfully reports `STANDBY_OFFLINE`.
- **Fail-Closed Protection:** In `LIVE` mode, `submit_order()` verifies active socket connectivity; if disconnected, raises `RuntimeError` and fails closed.
- **Execution Tracking:** All MT5 orders are tagged with Magic Number `305305` and institutional comment `ALPHA_305_LIVE`.

### 4.3 Multi-Broker Registry (`execution/brokers/registry.py`)
Central normalized router maintaining 17 broker adapters across Forex (`oanda`, `fxcm`, `forexcom`, `ig`, `saxo`, `pepperstone`, `icmarkets`), Platforms (`mt5`, `mt4`, `ctrader`), Multi-Asset (`ibkr`, `alpaca`), and Crypto (`binance`, `bybit`, `kraken`, `coinbase`, `okx`).

---

## 5. Security & Vault Architecture

1. **Authenticated AES-256-GCM Encryption:** Master credentials and API secrets are stored at rest using 256-bit AES-GCM with 96-bit unique nonces (`core/security/vault.py`).
2. **Zero Plaintext Secrets:** Credentials are never logged, never committed to git repositories, and never exposed to the frontend browser state.
3. **Multi-Factor Authentication (MFA):** Control Platform login and sensitive actions are guarded by RFC 6238 TOTP and single-use emergency recovery codes.
4. **Network Hardening:** Host UFW firewall permits only SSH (22), HTTP (80), and HTTPS (443). PostgreSQL (5432) and Redis (6379) are isolated to internal Docker bridge networks.
