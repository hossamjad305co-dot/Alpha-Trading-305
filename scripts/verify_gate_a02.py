"""Alpha Trading 305 - Gate A02 (Backend Test Suite & Health) Verification Engine."""
import os
import sys
import subprocess
import httpx
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE_FILE = os.path.join(PROJECT_ROOT, "docs", "acceptance", "A02-backend", "a02_backend_evidence.txt")

def run(cmd: str, cwd: str) -> tuple[int, str]:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    output = (res.stdout + "\n" + res.stderr).strip()
    return res.returncode, output

def execute_a02():
    evidence = []
    evidence.append("================================================================================")
    evidence.append("ALPHA TRADING 305 — GATE A02: BACKEND TEST SUITE & HEALTH VERIFICATION")
    evidence.append(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    evidence.append(f"Working Directory: {PROJECT_ROOT}")
    evidence.append("================================================================================\n")

    # 1. Run Complete Pytest Suite
    evidence.append("--- 1. FULL PYTEST TEST SUITE EXECUTION ---")
    start_time = datetime.now()
    code, out = run("py -m pytest -v --tb=short", PROJECT_ROOT)
    duration = (datetime.now() - start_time).total_seconds()
    evidence.append(f"pytest exit code: {code} (Duration: {duration:.2f}s)")
    evidence.append(f"Output Summary:\n{out}\n")

    # 2. Query Live Health Endpoint on VPS (40.160.86.156)
    evidence.append("--- 2. PRODUCTION VPS LIVE HEALTH ENDPOINT (/api/v1/health) ---")
    try:
        resp = httpx.get("http://40.160.86.156/api/v1/health", timeout=10.0)
        evidence.append(f"HTTP Status Code: {resp.status_code}")
        evidence.append(f"Response JSON:\n{resp.json()}\n")
        health_ok = resp.status_code == 200 and resp.json().get("status") == "healthy"
    except Exception as e:
        evidence.append(f"Health query error: {e}")
        health_ok = False

    is_pass = (code == 0 and health_ok)
    status_str = "PASS" if is_pass else "FAIL"
    evidence.append(f"================================================================================")
    evidence.append(f"GATE A02 FINAL VERDICT: {status_str}")
    evidence.append(f"================================================================================")

    final_text = "\n".join(evidence)
    with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
        f.write(final_text)
    print(final_text)

if __name__ == "__main__":
    execute_a02()
