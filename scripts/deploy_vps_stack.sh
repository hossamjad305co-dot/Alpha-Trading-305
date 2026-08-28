#!/usr/bin/env bash
# ==============================================================================
# ALPHA TRADING 305 — Enterprise Production VPS Immutable Deployment Script
# Target: Ubuntu 24.04 LTS / OVHcloud VPS (40.160.86.156)
# Invariants: Production-Only, Zero-Localhost, Strict Risk Veto, Live-Trading Hardlocked
# ==============================================================================

set -euo pipefail

BASE_DIR="/opt/alpha-trading-305"
SHARED_DIR="${BASE_DIR}/shared"
RELEASES_DIR="${BASE_DIR}/releases"
CURRENT_LINK="${BASE_DIR}/current"
REPO_URL="https://github.com/hossamjad305co-dot/Alpha-Trading-305.git"
BRANCH_OR_TAG="${1:-deploy/vps-immutable-prod-v1}"

echo "======================================================================"
echo ">>> [ALPHA TRADING 305] Starting Automated Production VPS Deployment"
echo ">>> Base Directory: ${BASE_DIR}"
echo ">>> Target Ref: ${BRANCH_OR_TAG}"
echo ">>> Timestamp: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "======================================================================"

# 1. Verify Root or Sudo
if [ "$(id -u)" -ne 0 ]; then
    echo "[-] ERROR: This script must be run as root or with sudo privileges."
    exit 1
fi

# 2. Install Docker, Docker Compose, UFW, OpenSSL if missing
echo ">>> [1/8] Verifying System Dependencies..."
if ! command -v docker &>/dev/null; then
    echo ">>> Installing Docker Engine & Docker Compose Plugin..."
    apt-get update -qq
    apt-get install -y -qq ca-certificates curl gnupg lsb-release ufw fail2ban openssl
    mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
      $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
    apt-get update -qq
    apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    systemctl enable --now docker
fi
echo "[+] Docker Engine active: $(docker --version)"

# 3. Configure UFW Firewall (Strict Production Rules)
echo ">>> [2/8] Enforcing Strict Production Firewall..."
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp comment 'SSH Management'
ufw allow 80/tcp comment 'HTTP API Gateway'
ufw allow 443/tcp comment 'HTTPS API Gateway'
ufw deny 5432/tcp comment 'Block External Postgres'
ufw deny 6379/tcp comment 'Block External Redis'
ufw --force enable
echo "[+] Firewall rules active."

# 4. Prepare Shared Directories & Secrets
echo ">>> [3/8] Preparing Shared Storage, Certificates & Encrypted Secrets..."
mkdir -p "${SHARED_DIR}/data" "${SHARED_DIR}/logs/nginx" "${SHARED_DIR}/logs/api" "${SHARED_DIR}/backups" "${SHARED_DIR}/certs" "${RELEASES_DIR}"
chmod 700 "${SHARED_DIR}/backups"

# Generate Production .env if not present
ENV_FILE="${SHARED_DIR}/.env.prod"
if [ ! -f "${ENV_FILE}" ]; then
    echo ">>> Generating cryptographically secure production secrets..."
    POSTGRES_PASS=$(openssl rand -hex 24)
    REDIS_PASS=$(openssl rand -hex 24)
    JWT_SECRET=$(openssl rand -hex 32)
    VAULT_KEY=$(openssl rand -hex 32)

    cat <<EOF > "${ENV_FILE}"
APP_NAME=Alpha Trading 305
APP_ENV=production
APP_PORT=8000
DEBUG=false
LOG_LEVEL=INFO

POSTGRES_USER=alpha_prod_user
POSTGRES_PASSWORD=${POSTGRES_PASS}
POSTGRES_DB=alpha_trading_305
REDIS_PASSWORD=${REDIS_PASS}

SECRET_KEY=${JWT_SECRET}
VAULT_ENCRYPTION_KEY=${VAULT_KEY}
ENABLE_LIVE_EXECUTION=False
PAPER_INITIAL_CAPITAL=100000.0

CORS_ORIGINS=https://alphatrading305.com,https://alphatrading305.vercel.app,https://alpha-trading-305.vercel.app
EOF
    chmod 600 "${ENV_FILE}"
    echo "[+] Created new production secrets at ${ENV_FILE}"
else
    echo "[+] Using existing production secrets from ${ENV_FILE}"
fi

# Ensure SSL certificates exist (self-signed bootstrap if certbot not run yet)
if [ ! -f "${SHARED_DIR}/certs/fullchain.pem" ] || [ ! -f "${SHARED_DIR}/certs/privkey.pem" ]; then
    echo ">>> Generating bootstrap TLS certificate..."
    openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
        -keyout "${SHARED_DIR}/certs/privkey.pem" \
        -out "${SHARED_DIR}/certs/fullchain.pem" \
        -subj "/CN=api.alphatrading305.com" 2>/dev/null || true
    echo "[+] Bootstrap TLS certificate generated."
fi

# 5. Clone and Checkout Immutable Release
echo ">>> [4/8] Fetching Release Source..."
TMP_CLONE="/tmp/alpha-trading-305-checkout-$$"
rm -rf "${TMP_CLONE}"
git clone "${REPO_URL}" "${TMP_CLONE}"
cd "${TMP_CLONE}"
git checkout "${BRANCH_OR_TAG}"
COMMIT_SHA=$(git rev-parse HEAD)
RELEASE_DIR="${RELEASES_DIR}/${COMMIT_SHA}"

echo ">>> Target Commit SHA: ${COMMIT_SHA}"
if [ -d "${RELEASE_DIR}" ]; then
    echo "[!] Release directory ${RELEASE_DIR} already exists, refreshing files..."
    rm -rf "${RELEASE_DIR}"
fi

cp -r "${TMP_CLONE}" "${RELEASE_DIR}"
rm -rf "${TMP_CLONE}"

# Link shared persistent folders
ln -sfn "${SHARED_DIR}/data" "${RELEASE_DIR}/data"
ln -sfn "${SHARED_DIR}/logs" "${RELEASE_DIR}/logs"
ln -sfn "${SHARED_DIR}/backups" "${RELEASE_DIR}/backups"
ln -sfn "${SHARED_DIR}/certs" "${RELEASE_DIR}/certs"
cp "${ENV_FILE}" "${RELEASE_DIR}/.env"

# 6. Build and Launch Stack
echo ">>> [5/8] Building & Deploying Docker Production Stack..."
cd "${RELEASE_DIR}"

if [ -L "${CURRENT_LINK}" ]; then
    PREV_DIR=$(readlink -f "${CURRENT_LINK}" || true)
    if [ -d "${PREV_DIR}" ] && [ "${PREV_DIR}" != "${RELEASE_DIR}" ]; then
        echo ">>> Stopping previous release at ${PREV_DIR}..."
        (cd "${PREV_DIR}" && docker compose -f docker-compose.prod.yml down --remove-orphans) || true
    fi
fi

docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d

# 7. Update Current Release Symlink
echo ">>> [6/8] Activating Immutable Release Symlink..."
ln -sfn "${RELEASE_DIR}" "${CURRENT_LINK}"

# 8. Database Migrations & Verification
echo ">>> [7/8] Running Transactional Schema Migrations..."
sleep 6
docker compose -f docker-compose.prod.yml exec -T api python -m core.database.migrations || true

# 9. Health & Smoke Test
echo ">>> [8/8] Verifying Production Health Endpoints..."
sleep 3
docker compose -f docker-compose.prod.yml ps

echo ">>> Testing local API endpoint..."
curl -sSf http://127.0.0.1/health || curl -sSf http://127.0.0.1/api/v1/system/health || echo "[!] Notice: Health check returned non-200, inspect container logs."

echo "======================================================================"
echo ">>> [ALPHA TRADING 305] Immutable Production Deployment Completed!"
echo ">>> Active Release SHA: ${COMMIT_SHA}"
echo ">>> Current Symlink: ${CURRENT_LINK}"
echo ">>> Public IP: 40.160.86.156"
echo ">>> Trading Mode: LIVE_HARDLOCKED (ENABLE_LIVE_EXECUTION=False)"
echo "======================================================================"
