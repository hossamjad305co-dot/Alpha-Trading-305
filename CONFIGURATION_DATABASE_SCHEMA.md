# CONFIGURATION DATABASE SCHEMA REFERENCE
**ALPHA TRADING 305 — AIFOS-V1**
**Schema Version:** 2.0-DYNAMIC | **Database Engines:** PostgreSQL 16 / TimescaleDB / SQLite

---

## 1. ENTITY-RELATIONSHIP ARCHITECTURE

The dynamic control platform introduces 11 persistent configuration entities to eliminate hard-coded enums and static configs:

```
┌─────────────────────────┐         ┌─────────────────────────┐
│     AIProviderRecord    │1       *│       AIModelRecord     │
├─────────────────────────┼─────────┼─────────────────────────┤
│ id (PK)                 │         │ id (PK)                 │
│ provider_id (UK)        │         │ model_id (UK)           │
│ provider_type           │         │ provider_id (FK)        │
│ api_base_url            │         │ capabilities_json       │
│ credential_ref_id (FK)  │         │ input/output_cost_1k    │
│ daily_budget_usd        │         │ reasoning_level         │
└─────────────────────────┘         └─────────────────────────┘
             │                                   │
             │1                                  │*
             ▼*                                  ▼
┌─────────────────────────┐         ┌─────────────────────────┐
│    AIWorkflowRecord     │         │   MarketEntityRecord    │
├─────────────────────────┤         ├─────────────────────────┤
│ id (PK)                 │         │ id (PK)                 │
│ workflow_code (UK)      │         │ symbol (UK)             │
│ role_configs_json       │         │ market_type             │
│ debate_rounds           │         │ primary_data_source_id  │
│ critic_model_id         │         │ primary_broker_id       │
│ judge_model_id          │         │ ai_workflow_id (FK)     │
└─────────────────────────┘         └─────────────────────────┘
```

---

## 2. TABLE SPECIFICATIONS

### `ai_provider_records`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | UUID string |
| `provider_id` | `VARCHAR(64)` | `UNIQUE, INDEX, NOT NULL` | Provider slug (`openai`, `xai`, `gemini`, `ollama_local`) |
| `display_name` | `VARCHAR(128)` | `NOT NULL` | Human-readable name |
| `provider_type` | `VARCHAR(64)` | `NOT NULL` | Engine type (`OPENAI`, `XAI`, `GEMINI`, `ANTHROPIC`, `DEEPSEEK`, `OLLAMA`, `VLLM`, `CUSTOM_REST`) |
| `api_base_url` | `VARCHAR(256)` | `NOT NULL` | Base URL endpoint |
| `credential_ref_id` | `VARCHAR(36)` | `FOREIGN KEY` | Encrypted vault reference in `credential_references` |
| `daily_budget_usd` | `FLOAT` | `DEFAULT 25.0` | Daily spend cap |
| `monthly_budget_usd`| `FLOAT` | `DEFAULT 500.0` | Monthly spend cap |
| `status` | `VARCHAR(32)` | `DEFAULT 'UNCONFIGURED'`| `UNCONFIGURED`, `CONNECTED`, `ERROR`, `DISABLED` |

### `market_data_source_records`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | UUID string |
| `source_id` | `VARCHAR(64)` | `UNIQUE, INDEX, NOT NULL` | Data source identifier |
| `name` | `VARCHAR(128)` | `NOT NULL` | Provider name |
| `category` | `VARCHAR(64)` | `DEFAULT 'REST_API'` | `REST_API`, `WEBSOCKET`, `RSS`, `WEBHOOK`, `CSV`, `JSON` |
| `field_mapping_json`| `TEXT` | `NOT NULL` | Dynamic JSON field mappings (`price`, `bid`, `ask`, `vol`, `time`) |
| `stale_threshold_sec`| `INTEGER` | `DEFAULT 60` | Stale-data watchdog threshold |

### `broker_connection_records`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | UUID string |
| `broker_id` | `VARCHAR(64)` | `UNIQUE, INDEX, NOT NULL` | Broker identifier (`alpaca_paper`, `binance_testnet`) |
| `broker_type` | `VARCHAR(64)` | `NOT NULL` | `ALPACA`, `BINANCE`, `METATRADER_5`, `INTERACTIVE_BROKERS`, `SIMULATOR` |
| `environment` | `VARCHAR(32)` | `DEFAULT 'PAPER'` | `PAPER`, `SANDBOX`, `TESTNET`, `DEMO`, `LIVE` |
| `is_live_permitted`| `BOOLEAN` | `DEFAULT FALSE` | Hard-locked to `False` |

### `server_node_records`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | UUID string |
| `server_id` | `VARCHAR(64)` | `UNIQUE, INDEX, NOT NULL` | Server identifier |
| `host_ip` | `VARCHAR(128)` | `NOT NULL` | Server IP or FQDN |
| `auth_type` | `VARCHAR(32)` | `DEFAULT 'SSH_KEY'` | `SSH_KEY`, `PASSWORD` (Vault-encrypted) |
| `status` | `VARCHAR(32)` | `DEFAULT 'ONLINE'` | `ONLINE`, `OFFLINE`, `MAINTENANCE` |

### `app_endpoint_config_records`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `frontend_url` | `VARCHAR(256)` | `NOT NULL` | Production frontend domain |
| `api_url` | `VARCHAR(256)` | `NOT NULL` | Backend API domain |
| `ws_url` | `VARCHAR(256)` | `NOT NULL` | Real-time WebSocket domain |
| `cors_origins_json` | `TEXT` | `NOT NULL` | Allowed CORS origins JSON array |
