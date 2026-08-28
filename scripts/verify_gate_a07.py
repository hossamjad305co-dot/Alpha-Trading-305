"""Alpha Trading 305 - Gate A07 (Live Agent Telemetry) Verification Engine."""
import os
import sys
import subprocess
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE_FILE = os.path.join(PROJECT_ROOT, "docs", "acceptance", "A07-live-agents", "a07_live_agents_evidence.txt")

def execute_a07():
    evidence = []
    evidence.append("================================================================================")
    evidence.append("ALPHA TRADING 305 — GATE A07: LIVE AGENT TELEMETRY ACCEPTANCE EVIDENCE")
    evidence.append(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    evidence.append("================================================================================\n")

    # 1. Run Agent Swarm and Departments Unit Tests
    evidence.append("--- 1. AGENT SWARM & DEPARTMENTS TEST SUITE ---")
    res = subprocess.run("py -m pytest tests/unit/test_multi_asset_agent_departments.py tests/unit/test_12_market_departments.py -v --tb=short", shell=True, capture_output=True, text=True, cwd=PROJECT_ROOT)
    evidence.append(f"pytest exit code: {res.returncode}")
    evidence.append(f"Output:\n{res.stdout + res.stderr}\n")
    tests_ok = res.returncode == 0

    # 2. Verify /control-center/live Page File
    evidence.append("--- 2. /control-center/live PAGE IMPLEMENTATION VERIFICATION ---")
    page_path = os.path.join(PROJECT_ROOT, "apps", "dashboard", "app", "control-center", "live", "page.tsx")
    page_exists = os.path.exists(page_path)
    evidence.append(f"Page file exists: {page_exists} ({page_path})")
    if page_exists:
        with open(page_path, "r", encoding="utf-8") as f:
            content = f.read()
        evidence.append(f"Page line count: {len(content.splitlines())}")
        evidence.append(f"Contains agent status list: {'AgentStatusItem' in content}")
        evidence.append(f"Contains broker connection panel: {'BrokerStatusItem' in content}")
        evidence.append(f"Contains live event feed filter: {'eventCategoryFilter' in content}")
        evidence.append(f"Contains emergency kill switch: {'handleToggleKillSwitch' in content}")

    is_pass = tests_ok and page_exists
    status_str = "PASS" if is_pass else "FAIL"
    evidence.append(f"\n================================================================================")
    evidence.append(f"GATE A07 FINAL VERDICT: {status_str}")
    evidence.append(f"================================================================================")

    final_text = "\n".join(evidence)
    with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
        f.write(final_text)
    print(final_text)

if __name__ == "__main__":
    execute_a07()
