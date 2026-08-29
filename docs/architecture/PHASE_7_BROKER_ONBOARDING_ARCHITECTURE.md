# ALPHA TRADING 305 / AIFOS-V1
## Phase 7 — Controlled Broker Onboarding & Multi-Platform Routing Architecture

---

### 1. Architecture Overview & Core Invariants

Phase 7 of **Alpha Trading 305 / AIFOS-V1** defines the controlled broker onboarding, multi-platform routing, and safe diagnostic verification pipeline.

```mermaid
flowchart TD
    subgraph Control_Plane [Linux VPS: 40.160.86.156 (Sole Control Plane)]
        UI[Control Center UI: /trading/accounts] -->|POST /api/v1/accounts| API[FastAPI Gateway]
        API --> V[AES-256-GCM Credential Vault]
        V -->|Stored Encrypted| MGR[AccountManager]
        MGR -->|Zero-Trust Scope| DIAG[ConnectionTester]
        
        PROP[Agent Trade Proposal] --> RISK[Deterministic Pre-Trade Risk Engine & Kill Switch]
        RISK -->|APPROVED| AR[Deterministic AccountRouter]
        AR -->|Matched Account| BR[Deterministic BrokerRouter]
        BR -->|Live Active Gate| HUB[Broker Registry / MT5 Bridge Hub]
    end

    subgraph Direct_Crypto [Direct API Connections]
        HUB -->|HTTPS REST HMAC-SHA256| BIN[Binance API / Testnet]
    end

    subgraph Local_Windows_Node [Windows Workstation: MT5-WIN-001 (Execution Worker Only)]
        HUB -->|Outbound TLS WebSocket Stream| WIN[MT5WindowsExecutionNode Daemon]
        WIN --> S1{Terminal Session Router}
        S1 -->|MT5_SESSION_01| T1[MT5 Terminal 1 - Live Forex Account]
        S1 -->|MT5_SESSION_02| T2[MT5 Terminal 2 - Live Multi-Asset Account]
        S1 -->|MT5_SESSION_03| T3[MT5 Terminal 3 - Demo Paper Account]
    end
```

---

### 2. Multi-Tier Status Classification & Truthful Telemetry

The architecture enforces a strict separation between supported catalogue specifications and physical operational states:

| Status Code | Semantic Meaning | Pre-Trade Risk Action |
| :--- | :--- | :--- |
| `NOT_CONFIGURED` | Account entry created without valid keys/credentials | Execution blocked |
| `CONNECTING` | Outbound handshake in progress | Execution blocked |
| `CONNECTED` | In-memory socket/API handshake verified | Paper/Demo trading allowed; Live requires activation |
| `DIAGNOSTIC_FAILED` | Broker API returned invalid authentication or network timeout | Execution blocked |
| `STANDBY_OFFLINE` | Windows MT5 execution worker or terminal offline | Execution blocked |
| `LIVE_READY` | LIVE account passing all pre-flight diagnostic gates | Standing by for explicit confirmation phrase |
| `LIVE_ACTIVE` | Operator completed exact confirmation phrase + MFA | Live execution enabled under Pre-Trade Risk surveillance |
| `DISABLED` | Operator toggled account off | Execution blocked |
| `REVOKED` | Cryptographic credentials purged from vault | Execution blocked |

---

### 3. MT5 Multi-Account & Multi-Terminal Isolation Invariant

1. **Deterministic Session Mapping**:
   Each trading account onboarded to `MT5-WIN-001` is assigned a unique `terminal_session_id` (`MT5_SESSION_01`, `MT5_SESSION_02`, `MT5_SESSION_03`).
2. **Command Verification**:
   The Windows execution worker compares the incoming `command.terminal_session_id` with the account's authorized session configuration.
3. **Cross-Session Veto**:
   Any mismatch immediately drops the command and returns `TERMINAL_SESSION_MISMATCH` with **0 broker requests**.
