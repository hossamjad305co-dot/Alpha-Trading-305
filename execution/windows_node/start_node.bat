@echo off
REM ==============================================================================
REM ALPHA TRADING 305 / AIFOS-V1 — WINDOWS MT5 EXECUTION NODE LAUNCHER
REM ==============================================================================

echo ==============================================================================
echo  ALPHA TRADING 305 / AIFOS-V1 — WINDOWS MT5 EXECUTION NODE
echo  Target VPS: 40.160.86.156 (Outbound TLS WebSocket)
echo  Device ID:  MT5-WIN-001
echo ==============================================================================

set PYTHONPATH=.
python execution/windows_node/bridge_node.py

pause
