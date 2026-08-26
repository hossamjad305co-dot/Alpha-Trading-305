# ALPHA TRADING 305 — VPS PRODUCTION DEPLOYMENT GUIDE
**Institutional Self-Hosted Deployment Manual (Ubuntu 22.04 / 24.04 LTS)**
**Date:** August 26, 2026 | **Author:** Lead DevOps & Security Engineer

---

## 1. ARCHITECTURAL OVERVIEW

Alpha Trading 305 is containerized to run 100% self-hosted on a dedicated or virtual private server (VPS).
The architecture preserves the strict thin-proxy pattern:
```
[Browser / Operator]
       │
       ▼ (Port 443 HTTPS / TLS 1.3)
[Nginx Reverse Proxy & SSL]
       ├───► [Next.js Dashboard & SSR Proxy] (Port 3000)
       │            │
       │            ▼
       └───► [FastAPI Authoritative Engine] (Port 8000)
                    │
                    ├──► [TimescaleDB / PostgreSQL] (Port 5432)
                    ├──► [Redis Tick Cache & Pub/Sub] (Port 6379)
                    ├──► [Qdrant Vector Episodic Memory] (Port 6333)
                    └──► [Celery / Async Market Worker]
```

---

## 2. PREREQUISITES & SERVER SIZING

* **Minimum Specs:** 4 vCPU, 8 GB RAM, 80 GB NVMe SSD.
* **Recommended Specs:** 8 vCPU, 16 GB RAM, 160 GB NVMe SSD.
* **Operating System:** Ubuntu 22.04 LTS or Ubuntu 24.04 LTS.

---

## 3. STEP 1: INITIAL SERVER HARDENING & PACKAGES

```bash
# 1. Update and upgrade Ubuntu packages
sudo apt update && sudo apt upgrade -y

# 2. Install essential dependencies
sudo apt install -y curl git ufw fail2ban certbot python3-certbot-nginx apt-transport-https ca-certificates gnupg

# 3. Configure least-privilege firewall (UFW)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp       # SSH (Consider moving to non-standard port)
sudo ufw allow 80/tcp       # HTTP ACME Challenge
sudo ufw allow 443/tcp      # HTTPS
sudo ufw enable
```

---

## 4. STEP 2: DOCKER & DOCKER COMPOSE INSTALLATION

```bash
# 1. Install Docker Engine
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 2. Enable non-root docker access
sudo usermod -aG docker $USER
newgrp docker

# 3. Verify Docker installation
docker version
docker compose version
```

---

## 5. STEP 3: DNS CONFIGURATION

Configure the following DNS records at your domain registrar (e.g. Cloudflare, Namecheap, GoDaddy):

| Type | Name / Host | Target / Value | TTL | Note |
| :--- | :--- | :--- | :--- | :--- |
| **A** | `@` (`alphatrading305.com`) | `YOUR_VPS_PUBLIC_IP` | 300s (Auto) | Primary Dashboard |
| **A** | `api` (`api.alphatrading305.com`) | `YOUR_VPS_PUBLIC_IP` | 300s (Auto) | Authoritative Backend |
| **CNAME** | `www` | `alphatrading305.com` | 300s (Auto) | Subdomain Alias |

---

## 6. STEP 4: SSL CERTIFICATES VIA LET'S ENCRYPT

```bash
# Obtain multi-domain SSL certificate
sudo certbot certonly --standalone -d alphatrading305.com -d www.alphatrading305.com -d api.alphatrading305.com --staple-ocsp -m admin@alphatrading305.com --agree-tos

# Copy certificates into project certs directory
sudo mkdir -p /var/www/alpha-trading-305/certs
sudo ln -sf /etc/letsencrypt /var/www/alpha-trading-305/certs
```

---

## 7. STEP 5: REPOSITORY CLONING & CONFIGURATION

```bash
# 1. Clone repository
cd /var/www
git clone https://github.com/hossamjad305co-dot/Alpha-Trading-305.git alpha-trading-305
cd alpha-trading-305
git checkout develop

# 2. Configure production environment file
cp .env.example .env
nano .env  # Input strong VAULT_ENCRYPTION_KEY, POSTGRES_PASSWORD, and SECRET_KEY
```

---

## 8. STEP 6: LAUNCH WITH PRODUCTION DEPLOYMENT SCRIPT

```bash
# Make deployment scripts executable
chmod +x scripts/*.sh

# Run zero-downtime automated deployment
bash scripts/deploy_vps.sh
```

---

## 9. STEP 7: AUTOMATED BACKUPS CRON SCHEDULE

```bash
# Add daily backup at 03:00 UTC to crontab
(crontab -l 2>/dev/null; echo "0 3 * * * cd /var/www/alpha-trading-305 && bash scripts/backup_restore.sh backup >> /var/log/alpha_backup.log 2>&1") | crontab -
```

---

## 10. SYSTEM MANAGEMENT & TROUBLESHOOTING

* **View live service logs:** `docker compose -f docker-compose.prod.yml logs -f --tail=100 api`
* **Restart stack:** `docker compose -f docker-compose.prod.yml restart`
* **Health Check Probe:** `bash scripts/health_check.sh`
* **Instant Rollback:** `bash scripts/rollback_vps.sh HEAD~1`
* **Database Restore:** `bash scripts/backup_restore.sh restore data/backups/alpha_db_YYYYMMDD.sql.gz`
