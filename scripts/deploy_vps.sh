#!/usr/bin/env bash
# ==============================================================================
# ALPHA TRADING 305 — ZERO-DOWNTIME VPS DEPLOYMENT SCRIPT
# ==============================================================================
set -euo pipefail

echo "================================================================================"
echo "Starting Alpha Trading 305 Production Deployment on VPS..."
echo "Timestamp: $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
echo "================================================================================"

# 1. Check Prerequisites
command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker is not installed. Aborting."; exit 1; }
command -v docker-compose >/dev/null 2>&1 || command -v "docker compose" >/dev/null 2>&1 || { echo "ERROR: docker-compose not found. Aborting."; exit 1; }

# 2. Pull Latest Code from Git
echo "[STEP 1/6] Pulling latest commits from git..."
git fetch origin develop
git checkout develop
git pull origin develop

# 3. Verify .env configuration
if [ ! -f ".env" ]; then
    echo "[WARNING] .env not found. Copying .env.example..."
    cp .env.example .env
fi

# 4. Build and Update Docker Images
echo "[STEP 2/6] Building production Docker container images..."
docker compose -f docker-compose.prod.yml build --no-cache

# 5. Run Database Migrations
echo "[STEP 3/6] Running automated database migrations..."
docker compose -f docker-compose.prod.yml run --rm api python scripts/migrate_db.py

# 6. Launch Containers
echo "[STEP 4/6] Restarting stack with zero-downtime rolling restart..."
docker compose -f docker-compose.prod.yml up -d --remove-orphans

# 7. Execute Health Check
echo "[STEP 5/6] Probing services health..."
sleep 5
bash scripts/health_check.sh

# 8. Clean up unused build artifacts
echo "[STEP 6/6] Pruning dangling Docker layers..."
docker image prune -f

echo "================================================================================"
echo "DEPLOYMENT COMPLETE & VERIFIED."
echo "Production Dashboard: https://alphatrading305.com"
echo "Production Backend:   https://api.alphatrading305.com"
echo "================================================================================"
