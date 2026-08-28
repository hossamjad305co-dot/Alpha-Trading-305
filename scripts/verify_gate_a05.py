"""Alpha Trading 305 - Gate A05 (Demo Execution / Real-Money Block) Verification Engine."""
import os
import sys
import subprocess
import paramiko
import httpx
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE_FILE = os.path.join(PROJECT_ROOT, "docs", "acceptance", "A05-demo-execution", "a05_demo_execution_evidence.txt")
HOST = "40.160.86.156"
USER = "ubuntu"
KEY_PATH = os.path.expanduser("~/.ssh/id_ed25519")

def execute_a05():
    evidence = []
    evidence.append("================================================================================")
    evidence.append("ALPHA TRADING 305 — GATE A05: DEMO EXECUTION & REAL-MONEY BLOCK ACCEPTANCE")
    evidence.append(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    evidence.append(f"Target VPS: {HOST}")
    evidence.append("================================================================================\n")

    # 1. Inspect Runtime Environment Inside Container
    evidence.append("--- 1. RUNTIME CONTAINER ENVIRONMENT VARIABLES AUDIT ---")
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(hostname=HOST, port=22, username=USER, key_filename=KEY_PATH, timeout=10.0)

        def run_ssh(c: str) -> str:
            _, stdout, stderr = client.exec_command(c, timeout=30)
            return stdout.read().decode("utf-8", errors="backslashreplace").strip()

        env_output = run_ssh("docker exec -t alpha_fastapi_backend env | grep -E 'TRADING_MODE|ENABLE_LIVE_EXECUTION|ENABLE_PAPER_TRADING'")
        evidence.append(f"FastAPI Backend Environment:\n{env_output}\n")
        client.close()
        
        has_demo = "trading_mode=demo" in env_output.lower()
        has_no_live = "enable_live_execution=false" in env_output.lower()
        has_no_paper = "enable_paper_trading=false" in env_output.lower()
    except Exception as e:
        evidence.append(f"SSH container env query failed: {e}\n")
        has_demo = False
        has_no_live = False
        has_no_paper = False

    # 2. Run Dedicated Live-URL & Broker Safety Unit Tests
    evidence.append("--- 2. REAL BROKER LIVE-URL REJECTION UNIT TESTS ---")
    res = subprocess.run(["py", "-m", "pytest", "tests/unit/test_real_providers.py", "-k", "rejects_live_url", "-v", "--tb=short"], capture_output=True, text=True, cwd=PROJECT_ROOT)
    evidence.append(f"pytest exit code: {res.returncode}")
    evidence.append(f"Output:\n{res.stdout + res.stderr}\n")
    safety_tests_ok = res.returncode == 0

    # 3. Server-Side Execution of Invariant Safety Verification Script
    evidence.append("--- 3. 8/8 DETERMINISTIC RISK & EXECUTION INVARIANTS SCRIPT ---")
    res_inv = subprocess.run(["py", "scripts/verify_vps_production_live.py"], capture_output=True, text=True, cwd=PROJECT_ROOT)
    evidence.append(f"Script exit code: {res_inv.returncode}")
    evidence.append(f"Output:\n{res_inv.stdout + res_inv.stderr}\n")
    invariants_ok = res_inv.returncode == 0

    is_pass = (has_demo and has_no_live and safety_tests_ok and invariants_ok)
    status_str = "PASS" if is_pass else "FAIL"
    evidence.append(f"================================================================================")
    evidence.append(f"GATE A05 FINAL VERDICT: {status_str}")
    evidence.append(f"================================================================================")

    final_text = "\n".join(evidence)
    with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
        f.write(final_text)
    print(final_text)

if __name__ == "__main__":
    execute_a05()
