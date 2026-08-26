# VPS PRODUCTION ARCHITECTURE
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Host OS:** Ubuntu 24.04 LTS

---

## 1. HARDWARE BASELINE & RESOURCE ALLOCATION

- **OS:** Ubuntu 24.04 LTS (x86-64)
- **CPU:** Minimum 6 vCPU
- **Memory:** Minimum 12 GB RAM
- **Storage:** Minimum 100 GB NVMe
- **GPU:** None (Production execution uses zero local GPU/CPU LLM inference to protect trading latency)
- **Time Sync:** NTP synchronized with sub-millisecond precision, all storage strictly in UTC.

---

## 2. CONTAINER TOPOLOGY (`docker-compose.prod.yml`)

```
                          [ Internet: Client Requests ]
                                       │
                                       ▼ (Ports 80 & 443 Only)
                          ┌───────────────────────────┐
                          │   alpha_nginx_proxy       │
                          │   (TLS / Security Headers)│
                          └─────────────┬─────────────┘
                                        │
           ┌────────────────────────────┴────────────────────────────┐
           ▼                                                         ▼
┌───────────────────────────┐                             ┌───────────────────────────┐
│   alpha_nextjs_dashboard  │                             │   alpha_fastapi_backend   │
│   (Port 3000 Internal)    │                             │   (Port 8000 Internal)    │
└───────────────────────────┘                             └─────────────┬─────────────┘
                                                                        │
        ┌───────────────────────────────────────────────────────────────┴───────────────┐
        ▼                                                                               ▼
┌───────────────────────────┐                                                ┌───────────────────────────┐
│ alpha_paper_orchestrator  │                                                │  alpha_market_scheduler   │
│ (Continuous 5s Loop)      │                                                │  (12 Market Calendars)    │
└──────────────┬────────────┘                                                └─────────────┬─────────────┘
               │                                                                           │
               └────────────────────────────┬──────────────────────────────────────────────┘
                                            ▼
                    ┌───────────────────────────────────────────────┐
                    │            alpha_internal_net                 │
                    │        (Isolated from Public Web)             │
                    └───────────────┬───────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    ▼                               ▼
     ┌─────────────────────────────┐ ┌─────────────────────────────┐
     │      alpha_postgres_db      │ │     alpha_redis_queue       │
     │      (PostgreSQL 16 UTC)    │ │     (Redis 7 AOF/Encrypted) │
     └─────────────────────────────┘ └─────────────────────────────┘
                    ▲
                    │ (Daily 03:00 UTC Snapshot)
     ┌─────────────────────────────┐
     │    alpha_backup_service     │
     │    (AES-256 / SHA-256)      │
     └─────────────────────────────┘
```

---

## 3. NETWORK ISOLATION & PORT POLICY

- **Publicly Accessible:** Ports `80` (HTTP -> HTTPS Redirect) and `443` (HTTPS TLS).
- **Internal / Blocked:** PostgreSQL (5432), Redis (6379), Docker Daemon API, FastAPI (8000), Next.js (3000) are attached strictly to `alpha_internal_net` (`internal: true`).
- **SSH Security:** Password login disabled; SSH key authentication with IP rate limiting.
