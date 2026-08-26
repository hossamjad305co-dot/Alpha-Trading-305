#!/usr/bin/env bash
# ==============================================================================
# ALPHA TRADING 305 — INSTANT VPS ROLLBACK SCRIPT
# ==============================================================================
set -euo pipefail

echo "================================================================================"
echo "Initiating Alpha Trading 305 Fast Rollback..."
echo "Timestamp: $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
echo "================================================================================"

TARGET_COMMIT="${1:-HEAD~1}"

echo "[ROLLBACK] Checking out previous stable git commit: ${TARGET_COMMIT}..."
git checkout "${TARGET_COMMIT}"

echo "[ROLLBACK] Rebuilding and launching previous container images..."
docker compose -f docker-compose.prod.yml up -d --build

echo "[ROLLBACK] Verifying rollback state..."
sleep 5
bash scripts/health_check.sh

echo "[ROLLBACK] Rollback successfully completed to ${TARGET_COMMIT}."
