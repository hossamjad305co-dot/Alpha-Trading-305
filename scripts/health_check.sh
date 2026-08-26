#!/usr/bin/env bash
# ==============================================================================
# ALPHA TRADING 305 — SYSTEM HEALTH PROBE SCRIPT
# ==============================================================================
set -euo pipefail

echo "Probing Alpha Trading 305 Service Health..."

# 1. Probe Backend API
API_URL="${API_URL:-http://localhost:8000/api/v1/system/health}"
echo -n "Checking FastAPI Backend (${API_URL})... "
if curl -sf "${API_URL}" >/dev/null 2>&1; then
    echo "OK (HEALTHY)"
else
    echo "FAILED / TIMEOUT"
fi

# 2. Probe Next.js Dashboard
DASHBOARD_URL="${DASHBOARD_URL:-http://localhost:3000}"
echo -n "Checking Next.js Dashboard (${DASHBOARD_URL})... "
if curl -sf "${DASHBOARD_URL}" >/dev/null 2>&1; then
    echo "OK (HEALTHY)"
else
    echo "FAILED / TIMEOUT"
fi

# 3. Check Docker Containers Status
if command -v docker >/dev/null 2>&1; then
    echo ""
    echo "Active Containers:"
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
fi
