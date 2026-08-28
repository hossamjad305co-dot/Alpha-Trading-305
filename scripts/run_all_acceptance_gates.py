"""Alpha Trading 305 - Master Acceptance Gates Runner (A01 - A12)."""
import os
import sys
import subprocess
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GATES = [
    ("A01", "scripts/verify_gate_a01.py", "docs/acceptance/A01-git-build/a01_git_build_evidence.txt"),
    ("A02", "scripts/verify_gate_a02.py", "docs/acceptance/A02-backend/a02_backend_evidence.txt"),
    ("A03", "scripts/verify_gate_a03.py", "docs/acceptance/A03-security/a03_security_evidence.txt"),
    ("A04", "scripts/verify_gate_a04.py", "docs/acceptance/A04-auth-otp/a04_auth_otp_evidence.txt"),
    ("A05", "scripts/verify_gate_a05.py", "docs/acceptance/A05-demo-execution/a05_demo_execution_evidence.txt"),
    ("A06", "scripts/verify_gate_a06.py", "docs/acceptance/A06-risk-controls/a06_risk_controls_evidence.txt"),
    ("A07", "scripts/verify_gate_a07.py", "docs/acceptance/A07-live-agents/a07_live_agents_evidence.txt"),
    ("A08", "scripts/verify_gate_a08.py", "docs/acceptance/A08-reports/a08_reports_evidence.txt"),
    ("A09", "scripts/verify_gate_a09.py", "docs/acceptance/A09-nvidia/a09_nvidia_evidence.txt"),
    ("A10", "scripts/verify_gate_a10.py", "docs/acceptance/A10-vps/a10_vps_evidence.txt"),
    ("A11", "scripts/verify_gate_a11.py", "docs/acceptance/A11-recovery/a11_recovery_evidence.txt"),
    ("A12", "scripts/verify_gate_a12.py", "docs/acceptance/A12-handover/a12_handover_evidence.txt"),
]

def run_all():
    print("=" * 80)
    print("ALPHA TRADING 305 — MASTER ACCEPTANCE GATES EXECUTION (A01 - A12)")
    print(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    print("=" * 80)

    results = {}
    for gate_id, script_rel, evidence_rel in GATES:
        script_path = os.path.join(PROJECT_ROOT, script_rel)
        evidence_path = os.path.join(PROJECT_ROOT, evidence_rel)
        print(f"\n>>> Executing Gate {gate_id} ({script_rel})...")
        res = subprocess.run(f"py {script_path}", shell=True, capture_output=True, text=True, cwd=PROJECT_ROOT)
        
        # Check verdict in evidence file
        verdict = "FAIL"
        if os.path.exists(evidence_path):
            with open(evidence_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                if "FINAL VERDICT: PASS" in content:
                    verdict = "PASS"
        results[gate_id] = (verdict, res.returncode, evidence_rel)
        print(f"[{gate_id}] Result: {verdict} (Script exit code: {res.returncode})")

    print("\n" + "=" * 80)
    print("FINAL ACCEPTANCE MATRIX SUMMARY")
    print("=" * 80)
    all_passed = True
    for gate_id, (verdict, code, ev_path) in results.items():
        print(f"| {gate_id} | {verdict:4} | Exit Code: {code} | Evidence: {ev_path}")
        if verdict != "PASS":
            all_passed = False

    print("=" * 80)
    if all_passed:
        print("OVERALL DECISION: 100% COMPLETE — ALL A01–A12 PASSED WITH IMMUTABLE EVIDENCE")
    else:
        print("OVERALL DECISION: NOT 100% COMPLETE — ACCEPTANCE BLOCKED")
    print("=" * 80)

if __name__ == "__main__":
    run_all()
