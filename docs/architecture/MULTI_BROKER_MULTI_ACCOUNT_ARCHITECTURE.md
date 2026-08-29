# ALPHA TRADING 305 / AIFOS-V1
## Multi-Broker, Multi-Account & Multi-Node Routing Architecture

---

### 1. Executive Summary & Core Architectural Invariant

Alpha Trading 305 / AIFOS-V1 incorporates a deterministic, multi-tier execution architecture supporting:
- **17 Canonical Brokers / Platforms** (MetaTrader 5, MetaTrader 4, cTrader, Binance, Bybit, Kraken, Coinbase, OKX, OANDA, FXCM, Forex.com, IG, Saxo, Pepperstone, IC Markets, Interactive Brokers, Alpaca).
- **Multiple Accounts Per Broker** (e.g. `ACC-MT5-001`, `ACC-MT5-002`, `ACC-BIN-001`, `ACC-BIN-002`).
- **Multiple MT5 Accounts Mapped to a Single Windows Execution Node** (`MT5-WIN-001`).
- **Isolated Terminal Sessions** (`MT5_SESSION_01`, `MT5_SESSION_02`, `MT5_SESSION_03`) preventing cross-account state pollution.
- **Strict Deterministic Routing** without any fallback or default selection.

```mermaid
flowchart TD
    subgraph Linux_Control_Plane [Linux Production VPS: 40.160.86.156]
        A[166 Specialist Agents FX-MAC-001..PRT-DEV-166] --> B[Trade Proposal]
        B --> C[Master Kill Switch & Pre-Trade Risk Engine]
        C -->|VETO| R1[BLOCK & AUDIT: Exactly 0 Broker Calls]
        C -->|APPROVED| D[Deterministic AccountRouter]
        D -->|Unambiguous Account / Environment Match| E[Deterministic BrokerRouter]
        D -->|Ambiguous / Mismatch| R2[BLOCK & AUDIT: AMBIGUOUS_ACCOUNT_ROUTING]
        E --> F[Account-Specific LIVE_ACTIVE Status Check]
        F -->|NOT LIVE_ACTIVE| R3[BLOCK & AUDIT: ACCOUNT_NOT_LIVE_ACTIVE]
        F -->|LIVE_ACTIVE| G[Execution Adapter / Bridge Hub]
    end

    subgraph Direct_Brokers [Direct Broker APIs]
        G -->|HTTPS HMAC-SHA256| H1[Binance / Bybit / Kraken / OANDA / IBKR / Alpaca]
    end

    subgraph Windows_Worker [Windows Execution Worker: MT5-WIN-001]
        G -->|WSS HMAC-SHA256 Encrypted Stream| I[MT5WindowsExecutionNode]
        I --> J{Authorization & Session Check}
        J -->|Mismatch| K[VETO: TERMINAL_SESSION_MISMATCH]
        J -->|Match: MT5_SESSION_01| L1[MT5 Terminal 1 - ICMarkets Live #1001]
        J -->|Match: MT5_SESSION_02| L2[MT5 Terminal 2 - Pepperstone Live #2002]
        J -->|Match: MT5_SESSION_03| L3[MT5 Terminal 3 - MetaQuotes Demo #3003]
    end
```

---

### 2. Entity Model & Data Contracts

#### 2.1 Canonical Broker Catalogue (`core/schemas/brokers.py`)
Each broker in `CANONICAL_BROKERS` is represented by an immutable `BrokerEntity`:
```python
class BrokerEntity(BaseModel):
    broker_id: str
    name: str
    broker_type: BrokerType  # CRYPTO, PLATFORM, FOREX, MULTI_ASSET
    supported_asset_classes: List[str]
    supported_environments: List[str]
    execution_node_required: bool  # True for MT5/MT4, False for direct REST/WS
    supports_multi_account: bool
    capabilities: List[BrokerCapability]
```

#### 2.2 Standard Execution Command Contract (`core/schemas/execution_command.py`)
All execution commands routed across nodes or direct adapters satisfy the unified contract:
- `command_id`: UUIDv4
- `broker_id`: Canonical broker ID (`MT5`, `BINANCE`, etc.)
- `account_id`: Specific account record ID (`acc-3b89f192424f`)
- `environment`: `LIVE`, `DEMO`, `SANDBOX`, `TESTNET`
- `execution_node_id`: Target worker ID (`MT5-WIN-001`)
- `terminal_session_id`: Target terminal instance (`MT5_SESSION_01`)
- `action`: `SUBMIT_ORDER`, `CANCEL_ORDER`, `MODIFY_ORDER`, `GET_POSITIONS`, `PING`
- `timestamp`: Epoch timestamp in seconds
- `deadline_ms`: Maximum execution latency allowed before auto-expiry (e.g. 2000ms)
- `signature`: HMAC-SHA256 signature generated over canonical JSON string

---

### 3. Deterministic Routing Pipeline

#### 3.1 Account Router (`execution/routing/account_router.py`)
Resolution adheres to strict precedence rules:
1. **Explicit Account ID**: If `proposal.account_id` is supplied, look up exact record. Verify environment (`LIVE` vs `DEMO`) matches `proposal.environment`. Verify agent assignment.
2. **Agent Assignment Matching**: If `proposal.agent_code` is provided, find all accounts where `agent_code` is assigned.
   - If exactly 1 account matches $\to$ Resolve successfully.
   - If $> 1$ accounts match $\to$ **BLOCK EXECUTION** with `AMBIGUOUS_ACCOUNT_ROUTING`.
3. **Broker Singleton Matching**: If `proposal.broker_id` is provided and exactly 1 account exists for that broker $\to$ Resolve. If $> 1 \to$ **BLOCK EXECUTION**.
4. **Zero Fallback Invariant**: Never route to "first account", "default account", or "fallback account".

#### 3.2 Broker Router (`execution/routing/broker_router.py`)
Resolves the exact adapter for the account's provider (`mt5`, `binance`, `oanda`, `ibkr`, etc.) and enforces environment isolation.

#### 3.3 Account-Specific Live Activation
Activating one account (`ACC-MT5-001`) to `LIVE_ACTIVE` requires:
- Explicit operator confirmation phrase: `"I understand this account can execute real-money orders."`
- Valid MFA token verification.
- Isolated state transition: sibling accounts (`ACC-MT5-002`) remain in their prior state (`CONNECTED` / `LIVE_READY`).

---

### 4. Windows Execution Node Multi-Account Servicing

The Windows workstation (`MT5-WIN-001`) runs `bridge_node.py` with multi-account configuration:
```python
authorized_accounts = {
    "ACC-MT5-001": {"server": "ICMarkets-Live01", "environment": "LIVE", "terminal_session_id": "MT5_SESSION_01"},
    "ACC-MT5-002": {"server": "Pepperstone-Live02", "environment": "LIVE", "terminal_session_id": "MT5_SESSION_02"},
    "ACC-MT5-003": {"server": "MetaQuotes-Demo", "environment": "DEMO", "terminal_session_id": "MT5_SESSION_03"},
}
```

#### Node-Level Defense-in-Depth Checks:
1. **Node Identity Match**: Rejects command if `device_id != "MT5-WIN-001"`.
2. **Signature Verification**: Verifies HMAC-SHA256 signature using `command_secret`.
3. **Deadline Expiry**: Rejects command if `now > timestamp + deadline_ms/1000`.
4. **Replay Deduplication**: Maintains bounded LRU cache of executed command IDs.
5. **Account Authorization**: Rejects command if `account_id` not in `authorized_accounts`.
6. **Environment Isolation**: Rejects command if `command.environment != account.environment`.
7. **Terminal Session Isolation**: Rejects command if `command.terminal_session_id != account.terminal_session_id`.

---

### 5. Invariant Summary Table

| Invariant | Implementation Mechanism | Enforcement Point |
|---|---|---|
| Zero Accidental Live Execution | `LIVE_ACTIVE` gate + MFA + confirmation phrase | `AccountManager.activate_live_account` |
| Ambiguous Routing Prevention | Fail-closed on multiple matches | `AccountRouter.resolve_account` |
| Environment Isolation | Strict `LIVE` vs `DEMO` validation | `AccountRouter`, `BrokerRouter`, `bridge_node.py` |
| Multi-Terminal Isolation | Per-session socket & `terminal_session_id` check | `bridge_node.py` on `MT5-WIN-001` |
| Emergency Halt | Master Kill Switch + Pre-Trade Risk Engine | `BrokerRegistry.execute_proposal` |
| Zero Live / Demo Orders | Invariant verified | Automated tests & verification script |
