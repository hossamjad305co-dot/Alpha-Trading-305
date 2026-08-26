# CONTROL PLATFORM REST API REFERENCE
**ALPHA TRADING 305 — AIFOS-V1**
**API Version:** 2.0-DYNAMIC | **Base URL:** `http://localhost:8000/api/v1` or `https://api.alphatrading305.com/api/v1`

---

## 1. AUTHENTICATION & SECURITY

All management requests require an `Authorization: Bearer <JWT_TOKEN>` header unless interacting with public health checks or OAuth callbacks.
Sensitive mutations (`Kill Switch`, `Restart Service`, `Delete Integration`, `Rotate Credentials`) require Step-Up MFA validation.

---

## 2. AI PLATFORM ENDPOINTS (`/api/v1/ai`)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/ai/providers` | List all configured AI Providers with status and budget limits |
| `POST` | `/api/v1/ai/providers` | Add new AI Provider with AES-256-GCM encrypted vault key |
| `POST` | `/api/v1/ai/providers/{id}/test` | Test target provider connection & latency |
| `GET` | `/api/v1/ai/providers/{id}/discover-models` | Query provider endpoint for accessible models |
| `DELETE`| `/api/v1/ai/providers/{id}` | Remove AI Provider and associated models |
| `GET` | `/api/v1/ai/models` | List all configured AI models and capability tags |
| `POST` | `/api/v1/ai/models` | Add custom AI model with context window and pricing specs |
| `GET` | `/api/v1/ai/workflows` | List Multi-Model Deliberation & Dialectic Workflows |
| `POST` | `/api/v1/ai/workflows` | Create new customizable Multi-Model workflow |

---

## 3. MARKET DATA PLATFORM ENDPOINTS (`/api/v1/markets`)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/markets/sources` | List all market data sources (REST, WebSocket, RSS) |
| `POST` | `/api/v1/markets/sources` | Add market data feed with custom JSON field mappings |
| `POST` | `/api/v1/markets/sources/{id}/test` | Test connection and check latency |
| `GET` | `/api/v1/markets/sources/{id}/preview`| Preview mapped real-time data payload |
| `GET` | `/api/v1/markets/entities` | List tradable assets, symbols, and watchlists |
| `POST` | `/api/v1/markets/entities` | Add new tradable market symbol without code changes |
| `GET` | `/api/v1/markets/info-sources` | List financial news, macro calendars, and sentiment feeds |
| `POST` | `/api/v1/markets/info-sources` | Add news feed with language, country, and credibility rating |

---

## 4. INFRASTRUCTURE & SERVERS ENDPOINTS (`/api/v1/infrastructure`)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/infrastructure/servers` | List all VPS server nodes, CPU/RAM/Disk telemetry |
| `POST` | `/api/v1/infrastructure/servers` | Register new Linux VPS host node |
| `POST` | `/api/v1/infrastructure/servers/{id}/action` | Execute safe allowlisted operational action (`restart_api`, `run_backup`, `health_scan`) |
| `GET` | `/api/v1/infrastructure/endpoints` | Get active frontend, API, WebSocket, and CORS URLs |
| `PUT` | `/api/v1/infrastructure/endpoints` | Update application URLs dynamically |
| `POST` | `/api/v1/infrastructure/endpoints/test` | Test response time and SSL health of any configured URL |

---

## 5. TRADING & STRATEGIES ENDPOINTS (`/api/v1/trading`)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/trading/strategies` | List all algorithmic & AI trading strategies |
| `POST` | `/api/v1/trading/strategies` | Create new trading strategy with entry/exit/indicator rules |
| `GET` | `/api/v1/trading/risk-profiles` | List institutional risk profiles and limits |
| `POST` | `/api/v1/trading/risk-profiles` | Create new parameterized risk profile |
| `GET` | `/api/v1/trading/brokers` | List broker sandbox connections |
| `GET` | `/api/v1/trading/paper/summary` | Get active Paper Trading Engine balance and open positions |
| `POST` | `/api/v1/trading/paper/submit-order`| Submit test paper order with modeled friction |
| `POST` | `/api/v1/trading/kill-switch/activate`| Sub-50ms Master Kill Switch |

---

## 6. DASHBOARD & GENERIC CONNECTORS (`/api/v1/dashboard`, `/api/v1/connectors`)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/dashboard/overview-telemetry` | Aggregated telemetry for Top Status Bar and Overview |
| `GET` | `/api/v1/dashboard/layout` | Get user custom dashboard layout |
| `PUT` | `/api/v1/dashboard/layout` | Save customized drag/drop/hide widget layout in database |
| `GET` | `/api/v1/dashboard/setup-wizard` | Get 13-step onboarding checklist progress |
| `POST` | `/api/v1/dashboard/setup-wizard/step`| Mark onboarding step completed/incomplete |
| `GET` | `/api/v1/connectors/manifests` | List all verified generic dynamic connector manifests |
| `GET` | `/api/v1/connectors/manifests/{id}` | Get typed JSON Schema definition for UI form generation |
| `POST` | `/api/v1/connectors/instantiate` | Instantiate dynamic connector with encrypted secret vault ref |
| `POST` | `/api/v1/connectors/test-manifest/{id}`| Run connection health check on manifest definition |
