"""Alpha Trading 305 - Acceptance Baseline Capture Script."""
import os
import sys
import subprocess
import paramiko
import json
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "docs", "acceptance", "A01-git-build", "baseline_capture.txt")

def run_local(cmd: str) -> str:
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=PROJECT_ROOT)
        return (res.stdout + res.stderr).strip()
    except Exception as e:
        return str(e)

def capture():
    lines = []
    lines.append(f"ALPHA TRADING 305 — ACCEPTANCE BASELINE CAPTURE")
    lines.append(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    lines.append("=" * 80)
    
    # 1. Local Git State
    lines.append("\n[1. LOCAL GIT STATE]")
    lines.append(f"Project Root: {PROJECT_ROOT}")
    lines.append(f"Git Remote: {run_local('git remote -v')}")
    lines.append(f"Current Branch: {run_local('git branch --show-current')}")
    lines.append(f"HEAD Commit SHA: {run_local('git rev-parse HEAD')}")
    lines.append(f"Latest Commits:\n{run_local('git log -n 5 --oneline')}")
    lines.append(f"Git Status Short:\n{run_local('git status -s')}")
    lines.append(f"Divergence from Origin:\n{run_local('git status -uno')}")

    # 2. Local Tooling & Runtime
    lines.append("\n[2. LOCAL RUNTIME VERSIONS]")
    lines.append(f"Python Version: {sys.version.split()[0]} ({sys.executable})")
    lines.append(f"Node Version: {run_local('node --version')}")
    lines.append(f"NPM Version: {run_local('npm --version')}")

    # 3. VPS Remote Runtime via SSH
    lines.append("\n[3. AUTHORITATIVE VPS BASELINE (40.160.86.156)]")
    host = "40.160.86.156"
    user = "ubuntu"
    key_path = os.path.expanduser("~/.ssh/id_ed25519")
    
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(hostname=host, port=22, username=user, key_filename=key_path, timeout=10.0)
        
        def run_ssh(c: str) -> str:
            _, stdout, stderr = client.exec_command(c, timeout=30)
            return stdout.read().decode("utf-8", errors="backslashreplace").strip()

        lines.append(f"SSH Auth: SUCCESS ({user}@{host}:22)")
        lines.append(f"VPS OS Release: {run_ssh('cat /etc/os-release | grep PRETTY_NAME')}")
        lines.append(f"Kernel & Arch: {run_ssh('uname -a')}")
        lines.append(f"Uptime: {run_ssh('uptime')}")
        lines.append(f"CPU vCores: {run_ssh('nproc')}")
        lines.append(f"RAM Allocation:\n{run_ssh('free -h')}")
        lines.append(f"Disk Usage (/):\n{run_ssh('df -h /')}")
        lines.append(f"Active Docker Release Link: {run_ssh('ls -la /opt/alpha-trading-305/current || true')}")
        lines.append(f"Running Docker Containers:\n{run_ssh('docker ps --format \"table {{.Names}}\t{{.Status}}\t{{.Ports}}\"')}")
        lines.append(f"UFW Firewall Rules:\n{run_ssh('sudo ufw status verbose')}")
        client.close()
    except Exception as e:
        lines.append(f"SSH VPS Query Failed: {e}")

    content = "\n".join(lines)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(content)
    print(content)
    print(f"\n[SAVED] Baseline capture written to {OUTPUT_FILE}")

if __name__ == "__main__":
    capture()
