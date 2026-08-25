@echo off
TITLE ALPHA TRADING 305 — INSTITUTIONAL 24/5 VPS LAUNCHER
COLOR 0A

echo ===============================================================================
echo                      ALPHA TRADING 305 — VPS 24/5 DAEMON
echo            Institutional Quantitative Execution & Control Center
echo ===============================================================================
echo Base Capital: $400.00 USD (Auto-Compounding Enabled)
echo Mode: ZERO_TOKEN_QUANT_MODE = True ($0.00 Token Spend)
echo Safety: Live Execution Lock = Active (Risk Engine Final Veto)
echo ===============================================================================
echo.

:: 1. Start Python FastAPI Backend Server
echo [*] Starting FastAPI Backend on http://0.0.0.0:8000 ...
start "ALPHA-305-BACKEND" cmd /k "python -m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000 --reload"

:: 2. Start Next.js 15 Control Center Dashboard
echo [*] Starting Next.js Control Center on http://localhost:3000 ...
cd apps\dashboard
start "ALPHA-305-DASHBOARD" cmd /k "npm run start || npm run dev"
cd ..\..

:: 3. Run Quantitative 24/5 Daemon with Auto-Restart Loop
echo [*] Starting Zero-Cost Quant Trading Daemon with Auto-Recovery Loop...
:LOOP
echo [%date% %time%] Running Quant Engine Cycle...
python scripts\run_quant_daemon.py
timeout /t 5 /nobreak >nul
goto LOOP
