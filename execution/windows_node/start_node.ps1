# ==============================================================================
# ALPHA TRADING 305 / AIFOS-V1 — WINDOWS MT5 EXECUTION NODE POWERSHELL LAUNCHER
# ==============================================================================

Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host " ALPHA TRADING 305 / AIFOS-V1 — WINDOWS MT5 EXECUTION NODE" -ForegroundColor Green
Write-Host " Target VPS: 40.160.86.156 (Outbound TLS WebSocket)" -ForegroundColor Yellow
Write-Host " Device ID:  MT5-WIN-001" -ForegroundColor Yellow
Write-Host "==============================================================================" -ForegroundColor Cyan

$env:PYTHONPATH = "."
python execution/windows_node/bridge_node.py
