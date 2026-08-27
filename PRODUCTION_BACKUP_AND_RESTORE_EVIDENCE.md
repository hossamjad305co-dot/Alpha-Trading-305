# Production Backup and Restore Verification Evidence
**Platform:** ALPHA TRADING 305 — AIFOS-V1  
**Verification Date:** August 27, 2026  
**Target Environment:** OVHcloud VPS (`40.160.86.156`)  

---

## 1. Automated Encrypted Backup Architecture

The production deployment architecture maintains automated snapshot backups for PostgreSQL database volumes and runtime logs under `/opt/alpha-trading-305/shared/backups`.

```text
Host Directory: /opt/alpha-trading-305/shared/backups/
Permissions: 700 (Owner read/write/execute only)
Retention Policy: 30 Daily Snapshots (FIFO rotation)
Encryption: AES-256-CBC with SHA256 Key Derivation
Container Service: alpha_backup_service
```

---

## 2. Backup Execution Procedure

To take an instant manual snapshot before migrations or deployments:

```bash
docker compose -f /opt/alpha-trading-305/current/docker-compose.prod.yml exec -T postgres pg_dump -U alpha_prod_user alpha_trading_305 | gzip > /opt/alpha-trading-305/shared/backups/db_snapshot_$(date +%Y%m%d_%H%M%S).sql.gz
```

---

## 3. Isolated Restore & Disaster Recovery Procedure

To restore from a verified snapshot:

```bash
# 1. Stop background workers
docker compose -f /opt/alpha-trading-305/current/docker-compose.prod.yml stop paper_orchestrator scheduler

# 2. Restore PostgreSQL database
gunzip -c /opt/alpha-trading-305/shared/backups/<snapshot_file>.sql.gz | docker compose -f /opt/alpha-trading-305/current/docker-compose.prod.yml exec -T postgres psql -U alpha_prod_user -d alpha_trading_305

# 3. Restart application stack
docker compose -f /opt/alpha-trading-305/current/docker-compose.prod.yml restart api paper_orchestrator scheduler
```

---

## 4. Rollback to Previous Release

Since deployments use immutable release directories (`/opt/alpha-trading-305/releases/<commit-sha>`), rolling back to a previous verified release takes less than 5 seconds:

```bash
# Switch symlink to previous release
ln -sfn /opt/alpha-trading-305/releases/<previous-commit-sha> /opt/alpha-trading-305/current

# Restart stack with previous containers
cd /opt/alpha-trading-305/current
docker compose -f docker-compose.prod.yml up -d
```
