# ALPHA TRADING 305 — PRODUCTION OPERATIONS RUNBOOK

---

## 1. System Identity & Environments

- **Production Target:** `40.160.86.156` (OVHcloud VPS, Ubuntu 24.04 LTS)
- **Active Release Symlink:** `/opt/alpha-trading-305/current`
- **Immutable Releases:** `/opt/alpha-trading-305/releases/<commit_sha>`
- **Shared Storage:** `/opt/alpha-trading-305/shared/` (`.env.prod`, `backups/`, `data/`, `certs/`, `logs/`)
- **Active Operational Mode:** `TRADING_MODE=demo`, `ENABLE_LIVE_EXECUTION=false`
- **Dashboard URL:** `http://40.160.86.156`
- **API URL:** `http://40.160.86.156/api/v1`

---

## 2. Docker Container Stack

| Container | Image | Purpose | Port Bindings |
| :--- | :--- | :--- | :--- |
| `alpha_nginx_proxy` | `nginx:alpine` | Reverse Proxy & TLS Gate | `0.0.0.0:80->80`, `0.0.0.0:443->443` |
| `alpha_fastapi_backend` | `<sha>-api` | Core FastAPI REST Backend | Internal `8000/tcp` |
| `alpha_nextjs_dashboard` | `<sha>-dashboard` | Next.js 15 Management UI | Internal `3000/tcp` |
| `alpha_paper_orchestrator`| `<sha>-worker` | Demo Portfolio Engine | Internal worker |
| `alpha_market_scheduler` | `<sha>-api` | Session & Calendar Worker | Internal worker |
| `alpha_postgres_db` | `postgres:16-alpine` | Primary Ledger & User DB | Internal `5432/tcp` (UFW blocked) |
| `alpha_redis_queue` | `redis:7-alpine` | Signal Queue & Cache | Internal `6379/tcp` (UFW blocked) |
| `alpha_backup_service` | `alpine:latest` | Automated DB SQL Dumps | Internal cron worker |

---

## 3. Emergency Operations & Fail-Closed Protocols

### 3.1 Master Kill Switch
- **Endpoint:** `POST /api/v1/control-center/emergency/kill-switch?confirm=true&reason=Operator_Manual_Halt`
- **Effect:** Immediately halts all order generation, cancels open demo orders, and locks the execution pipeline.
- **Deactivation:** `POST /api/v1/control-center/emergency/reset`

### 3.2 Automated Risk Invariants
- **Daily Drawdown Lock:** Capped at $6.00 (1.5% NAV on $400 base capital). If reached, trading is automatically halted until midnight UTC.
- **Max Leverage:** Capped strictly at 5.0x (30.0x institutional Forex sandbox limit).
- **Max Allocation per Opportunity:** 10% NAV maximum.

---

## 4. Disaster Recovery & Rollback Procedure

To roll back to any previous immutable release on the VPS:
```bash
# 1. SSH into VPS
ssh ubuntu@40.160.86.156

# 2. Update symlink to target release
sudo ln -sfn /opt/alpha-trading-305/releases/<previous_commit_sha> /opt/alpha-trading-305/current

# 3. Restart container stack
cd /opt/alpha-trading-305/current
sudo docker compose -f docker-compose.prod.yml up -d
sudo docker restart alpha_nginx_proxy
```

---

## 5. Daily Backup Verification

Database backups are automatically stored every 6 hours in `/opt/alpha-trading-305/shared/backups/`.
To inspect or restore:
```bash
ls -la /opt/alpha-trading-305/shared/backups/
# Restore latest dump:
cat /opt/alpha-trading-305/shared/backups/db_backup_<timestamp>.sql | sudo docker exec -i alpha_postgres_db psql -U alpha_user -d alpha_trading_305
```
