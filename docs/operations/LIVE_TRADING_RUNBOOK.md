# ALPHA TRADING 305 / AIFOS-V1 — LIVE TRADING OPERATIONS RUNBOOK

**Document Version:** `2.0.0-PROD`  
**Audience:** Production Engineering, Quantitative Operations, DevSecOps, Risk Officers  
**Host Environment:** Ubuntu Linux VPS (`40.160.86.156`)

---

## 1. Quick Reference & System Health

### 1.1 Key URLs and Interfaces
- **Web Dashboard:** `https://40.160.86.156` (or configured public domain)
- **API Health Check:** `http://127.0.0.1:8000/api/v1/health` (Internal: `curl -s http://127.0.0.1:8000/api/v1/health`)
- **Control Center Overview:** `http://127.0.0.1:8000/api/v1/control-center/overview`

### 1.2 System Topology Check
On authoritative host `40.160.86.156`:
```bash
cd /opt/alpha-trading-305/current
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```
**Expected Active Containers:**
1. `alpha_nginx_proxy` (Up - Ports 80, 443)
2. `alpha_nextjs_dashboard` (Up - Port 3000)
3. `alpha_fastapi_backend` (Up - Port 8000)
4. `alpha_paper_orchestrator` (Up)
5. `alpha_market_scheduler` (Up)
6. `alpha_postgres_db` (Up - Port 5432 internal)
7. `alpha_redis_queue` (Up - Port 6379 internal)
8. `alpha_backup_service` (Up)

---

## 2. Emergency Operational Procedures

### 2.1 Master Emergency Kill Switch Activation
In case of anomalous market volatility, broker feed malfunction, or critical execution anomalies:

#### Option A: Web UI Control Center
1. Navigate to **Control Center -> Live Operations** (`/control-center/live`).
2. Click the red **Emergency Kill Switch** button.
3. Confirm the emergency trigger dialog.
4. Verify the status banner shifts to **KILL SWITCH ACTIVE** in red.

#### Option B: Authenticated API Command
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/control-center/emergency/kill-switch?confirm=true" \
     -H "Authorization: Bearer <ADMIN_SESSION_TOKEN>"
```

#### Option C: Python Host Console Trigger
```bash
docker exec -it alpha_fastapi_backend python -c "
from core.risk.kill_switch import kill_switch
kill_switch.activate('OPERATOR_HOST_CONSOLE_EMERGENCY')
print('KILL SWITCH ENGAGED: is_active =', kill_switch.is_active)
"
```

### 2.2 Resetting the Kill Switch
After investigating and resolving the root cause:
```bash
docker exec -it alpha_fastapi_backend python -c "
from core.risk.kill_switch import kill_switch
kill_switch.deactivate('INCIDENT_RESOLVED_OPERATOR_SIGN_OFF')
print('KILL SWITCH DEACTIVATED: is_active =', kill_switch.is_active)
"
```

---

## 3. Credential & Broker Management

### 3.1 Adding or Updating Binance Credentials
Credentials must be stored securely using the AES-256-GCM Vault:

```bash
docker exec -it alpha_fastapi_backend python -c "
from core.security.account_manager import get_account_manager
mgr = get_account_manager()
mgr.register_broker_account(
    account_id='binance_live_primary',
    account_name='Binance Live Institutional',
    provider='binance',
    environment='LIVE',
    credentials={
        'api_key': '<YOUR_BINANCE_API_KEY>',
        'api_secret': '<YOUR_BINANCE_API_SECRET>'
    }
)
print('Binance Live Credentials Registered in AES-256-GCM Vault.')
"
```

### 3.2 Testing Broker Connection Diagnostics
```bash
docker exec -it alpha_fastapi_backend python -c "
import asyncio
from core.security.connection_tester import UniversalConnectionTester
tester = UniversalConnectionTester()
res = asyncio.run(tester.test_account_connection('binance_live_primary'))
print('Connection Status:', res.status.value, '| Latency:', res.latency_ms, 'ms | Message:', res.message)
"
```

---

## 4. Backup & Disaster Recovery

### 4.1 Creating an Immediate Database Backup
```bash
sudo mkdir -p /opt/alpha-trading-305/shared/backups
docker exec -t alpha_postgres_db pg_dump -U alpha_prod_user alpha_trading_305 > /opt/alpha-trading-305/shared/backups/backup_manual_$(date +%s).sql
ls -lh /opt/alpha-trading-305/shared/backups/
```

### 4.2 Restoring Database from Backup
```bash
# 1. Stop background processing
docker stop alpha_paper_orchestrator alpha_market_scheduler

# 2. Restore PostgreSQL dump
docker exec -i alpha_postgres_db psql -U alpha_prod_user alpha_trading_305 < /opt/alpha-trading-305/shared/backups/<BACKUP_FILE>.sql

# 3. Restart services
docker start alpha_paper_orchestrator alpha_market_scheduler
```

---

## 5. Deployment & Release Management

To deploy a new release to the VPS:
```bash
# From local machine:
python scripts/deploy_to_vps_production.py
```
The deployment script will:
1. Generate a pre-deployment database snapshot.
2. Package the clean git working tree into a release tarball.
3. SFTP transfer and extract to `/opt/alpha-trading-305/releases/<COMMIT_SHA>`.
4. Symlink `/opt/alpha-trading-305/current` to the new release.
5. Rebuild and launch Docker containers with zero downtime.
6. Run database migrations and execute live health verification.
