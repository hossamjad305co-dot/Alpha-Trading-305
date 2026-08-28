#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="/opt/alpha-trading-305"
SHARED_DIR="${BASE_DIR}/shared"
RELEASES_DIR="${BASE_DIR}/releases"
CURRENT_LINK="${BASE_DIR}/current"
COMMIT_SHA="2d32098864527c90553cbfdf7455652fe642ea7c"
RELEASE_DIR="${RELEASES_DIR}/${COMMIT_SHA}"

echo "======================================================================"
echo ">>> [ALPHA TRADING 305] Deploying Immutable Commit: ${COMMIT_SHA}"
echo "======================================================================"

# 1. Prepare release directory
mkdir -p "${RELEASE_DIR}"
tar -xzf /tmp/alpha_prod_release.tar.gz -C "${RELEASE_DIR}"

# 2. Shared storage & environment
mkdir -p "${SHARED_DIR}/data" "${SHARED_DIR}/logs/nginx" "${SHARED_DIR}/logs/api" "${SHARED_DIR}/backups" "${SHARED_DIR}/certs"
chmod 700 "${SHARED_DIR}/backups"

ln -sfn "${SHARED_DIR}/data" "${RELEASE_DIR}/data"
ln -sfn "${SHARED_DIR}/logs" "${RELEASE_DIR}/logs"
ln -sfn "${SHARED_DIR}/backups" "${RELEASE_DIR}/backups"
ln -sfn "${SHARED_DIR}/certs" "${RELEASE_DIR}/certs"

cp "${SHARED_DIR}/.env.prod" "${RELEASE_DIR}/.env"

# Ensure FASTAPI_BACKEND_URL in .env
if ! grep -q 'FASTAPI_BACKEND_URL' "${RELEASE_DIR}/.env"; then
    echo "FASTAPI_BACKEND_URL=http://api:8000" >> "${RELEASE_DIR}/.env"
fi

# Ensure self-signed TLS bootstrap cert exists if Let's Encrypt not yet present
if [ ! -f "${SHARED_DIR}/certs/fullchain.pem" ] || [ ! -f "${SHARED_DIR}/certs/privkey.pem" ]; then
    echo ">>> Generating bootstrap TLS certificate..."
    openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
        -keyout "${SHARED_DIR}/certs/privkey.pem" \
        -out "${SHARED_DIR}/certs/fullchain.pem" \
        -subj "/CN=api.alphatrading305.com" 2>/dev/null || true
fi

# 3. Stop old containers cleanly
echo ">>> Gracefully stopping existing alpha containers..."
docker rm -f $(docker ps -aq --filter "name=alpha_") 2>/dev/null || true

# 4. Build and start stack
cd "${RELEASE_DIR}"
echo ">>> Launching Docker production containers..."
docker compose -f docker-compose.prod.yml up -d

# 5. Update symlink
ln -sfn "${RELEASE_DIR}" "${CURRENT_LINK}"

# 6. Wait for DB and run schema migrations
echo ">>> Waiting 8 seconds for database initialization..."
sleep 8

echo ">>> Running schema migrations inside API container..."
docker compose -f docker-compose.prod.yml exec -T api python -m core.database.migrations

# 7. Check container status
echo ">>> Stack status:"
docker compose -f docker-compose.prod.yml ps

echo "======================================================================"
echo ">>> Deployment completed successfully for commit ${COMMIT_SHA}"
echo "======================================================================"
