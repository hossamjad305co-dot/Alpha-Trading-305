"""Alpha Trading 305 - Gate A01 (Git & Strict Build) Verification Engine."""
import os
import sys
import subprocess
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASHBOARD_DIR = os.path.join(PROJECT_ROOT, "apps", "dashboard")
EVIDENCE_FILE = os.path.join(PROJECT_ROOT, "docs", "acceptance", "A01-git-build", "a01_git_build_evidence.txt")

def run(cmd: str, cwd: str) -> tuple[int, str]:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    output = (res.stdout + "\n" + res.stderr).strip()
    return res.returncode, output

def execute_a01():
    evidence = []
    evidence.append("================================================================================")
    evidence.append("ALPHA TRADING 305 — GATE A01: GIT & STRICT BUILD ACCEPTANCE EVIDENCE")
    evidence.append(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    evidence.append(f"Working Directory: {PROJECT_ROOT}")
    evidence.append("================================================================================\n")

    # 1. Git Verification
    evidence.append("--- 1. GIT STATUS & BRANCH ALIGNMENT ---")
    code, out = run("git branch --show-current", PROJECT_ROOT)
    evidence.append(f"Active Branch: {out} (Exit Code: {code})")
    code, out = run("git rev-parse HEAD", PROJECT_ROOT)
    evidence.append(f"Current HEAD Commit SHA: {out}")
    code, out = run("git log -n 3 --oneline", PROJECT_ROOT)
    evidence.append(f"Recent Commits:\n{out}\n")

    # 2. Check next.config.js for bypasses
    evidence.append("--- 2. NEXT.CONFIG.JS BYPASS AUDIT ---")
    next_cfg_path = os.path.join(DASHBOARD_DIR, "next.config.js")
    with open(next_cfg_path, "r", encoding="utf-8") as f:
        cfg_content = f.read()
    evidence.append(f"next.config.js content:\n{cfg_content}")
    has_ts_ignore = "ignoreBuildErrors" in cfg_content
    has_eslint_ignore = "ignoreDuringBuilds" in cfg_content
    evidence.append(f"ignoreBuildErrors present: {has_ts_ignore} (MUST BE FALSE)")
    evidence.append(f"ignoreDuringBuilds present: {has_eslint_ignore} (MUST BE FALSE)\n")

    # 3. TypeScript Strict Type Check
    evidence.append("--- 3. TYPESCRIPT STRICT TYPE CHECK (npx tsc --noEmit) ---")
    code, out = run("npx tsc --noEmit", DASHBOARD_DIR)
    evidence.append(f"npx tsc --noEmit exit code: {code}")
    evidence.append(f"Output:\n{out if out else '(0 errors - completely clean)'}\n")

    # 4. ESLint Check
    evidence.append("--- 4. ESLINT LINTING CHECK (npm run lint) ---")
    code, out = run("npm run lint", DASHBOARD_DIR)
    evidence.append(f"npm run lint exit code: {code}")
    evidence.append(f"Output:\n{out}\n")

    # 5. Next.js Production Build
    evidence.append("--- 5. NEXT.JS PRODUCTION BUILD (npm run build) ---")
    code, out = run("npm run build", DASHBOARD_DIR)
    evidence.append(f"npm run build exit code: {code}")
    evidence.append(f"Output:\n{out}\n")

    # Determine Gate Status
    is_pass = (
        not has_ts_ignore
        and not has_eslint_ignore
        and code == 0
    )
    status_str = "PASS" if is_pass else "FAIL"
    evidence.append(f"================================================================================")
    evidence.append(f"GATE A01 FINAL VERDICT: {status_str}")
    evidence.append(f"================================================================================")

    final_text = "\n".join(evidence)
    with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
        f.write(final_text)
    print(final_text)

if __name__ == "__main__":
    execute_a01()
