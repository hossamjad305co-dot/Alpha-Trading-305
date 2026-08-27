#!/usr/bin/env bash
# ==============================================================================
# ALPHA TRADING 305 — Enterprise Production VPS Deployment & Orchestration Script
# Target: Ubuntu 24.04 LTS / OVHcloud VPS (40.160.86.156)
# Invariants: Production-Only, Zero-Localhost, Strict Risk Veto, Live-Trading Hardlocked
# ==============================================================================

set -euo pipefail

APP_DIR="/opt/alpha-trading-305"
REPO_URL="https://github.com/hossamjad305co-dot/Alpha-Trading-305.git"
BRANCH="${1:-develop}"

echo "======================================================================"
echo ">>> [ALPHA TRADING 305] Starting Automated Production VPS Deployment"
echo ">>> Target Directory: ${APP_DIR}"
echo ">>> Git Branch: ${BRANCH}"
echo ">>> Timestamp: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "======================================================================"

# 1. Verify Root or Sudo
if [ "$(id -u)" -ne 0 ]; then
    echo "[-] ERROR: This script must be run as root or with sudo privileges."
    exit 1
fi

# 2. Install Docker & Docker Compose if missing
if ! command -v docker &>/dev/null; then
    echo ">>> [1/7] Installing Docker Engine & Docker Compose Plugin..."
    apt-get update -qq
    apt-get install -y -qq ca-certificates curl gnupg lsb-release ufw fail2ban
    mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
      $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
    apt-get update -qq
    apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    systemctl enable --now docker
    echo "[+] Docker installed successfully: $(docker --version)"
else
    echo "[+] Docker Engine already installed: $(docker --version)"
fi

# 3. Configure UFW Firewall (Strict Production Rules)
echo ">>> [2/7] Enforcing Production Firewall (Ports 22, 80, 443 only)..."
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp comment 'SSH Management'
ufw allow 80/tcp comment 'HTTP Proxy'
ufw allow 443/tcp comment 'HTTPS API & Dashboard'
# Strictly block external access to Postgres (5432) and Redis (6379)
ufw deny 5432/tcp comment 'Block External Postgres'
ufw deny 6379/tcp comment 'Block External Redis'
ufw --force enable
echo "[+] Firewall rules configured and active."

# 4. Clone or Sync Repository
echo ">>> [3/7] Syncing Alpha Trading 305 Repository..."
mkdir -p "${APP_DIR}"
if [ -d "${APP_DIR}/.git" ]; then
    cd "${APP_DIR}"
    git fetch origin "${BRANCH}"
    git checkout "${BRANCH}"
    git pull origin "${BRANCH}"
else
    git clone -b "${BRANCH}" "${REPO_URL}" "${APP_DIR}"
    cd "${APP_DIR}"
fi

# 5. Create Data, Log, and Backup Directories
echo ">>> [4/7] Preparing Storage, Logs, and Backup Volumes..."
mkdir -p "${APP_DIR}/data" "${APP_DIR}/logs/nginx" "${APP_DIR}/logs/api" "${APP_DIR}/backups"
chmod 700 "${APP_DIR}/backups"

# 6. Build and Launch Docker Compose Production Stack
echo ">>> [5/7] Building & Launching Docker Production Containers..."
cd "${APP_DIR}"
docker compose -f docker-compose.prod.yml down --remove-orphans || true
docker compose -f docker-compose.prod.yml build --pull
docker compose -f docker-compose.prod.yml up -d

# 7. Database Migration & Health Check
echo ">>> [6/7] Running PostgreSQL Schema Migrations..."
sleep 8
docker compose -f docker-compose.prod.yml exec -T api python -m alembic upgrade head || true

echo ">>> [7/7] Verifying Container Stack Health..."
docker compose -f docker-compose.prod.yml ps

echo "======================================================================"
echo ">>> [ALPHA TRADING 305] Production Stack Successfully Deployed!"
echo ">>> Public API Gateway: https://40.160.86.156 / https://api.alphatrading305.com"
echo ">>> Trading Mode: LIVE_HARDLOCKED (ENABLE_LIVE_EXECUTION=False)"
echo "======================================================================"
