"""Alpha Trading 305 - Gate A10 (OVH VPS Production Infrastructure) Verification Engine."""
import os
import sys
import paramiko
import httpx
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE_FILE = os.path.join(PROJECT_ROOT, "docs", "acceptance", "A10-vps", "a10_vps_evidence.txt")
HOST = "40.160.86.156"
PORT = 22
USER = "ubuntu"
KEY_PATH = os.path.expanduser("~/.ssh/id_ed25519")

def execute_a10():
    evidence = []
    evidence.append("================================================================================")
    evidence.append("ALPHA TRADING 305 — GATE A10: OVH VPS INFRASTRUCTURE ACCEPTANCE EVIDENCE")
    evidence.append(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    evidence.append(f"Target VPS IPv4: {HOST}:{PORT}")
    evidence.append("================================================================================\n")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(hostname=HOST, port=PORT, username=USER, key_filename=KEY_PATH, timeout=10.0)

        def run_ssh(c: str) -> str:
            _, stdout, stderr = client.exec_command(c, timeout=30)
            return stdout.read().decode("utf-8", errors="backslashreplace").strip()

        # 1. System OS & Resources
        evidence.append("--- 1. SYSTEM OS & HARDWARE RESOURCES ---")
        evidence.append(f"OS: {run_ssh('cat /etc/os-release | grep PRETTY_NAME')}")
        evidence.append(f"Kernel: {run_ssh('uname -r')}")
        evidence.append(f"vCPUs: {run_ssh('nproc')}")
        evidence.append(f"Memory:\n{run_ssh('free -h')}")
        evidence.append(f"Disk:\n{run_ssh('df -h /')}\n")

        # 2. Docker Containers Health
        evidence.append("--- 2. DOCKER PRODUCTION STACK STATUS ---")
        containers_table = run_ssh("docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'")
        evidence.append(f"{containers_table}\n")

        # 3. UFW Firewall Enforcement
        evidence.append("--- 3. UFW FIREWALL RULES & NETWORK PRIVACY ---")
        ufw_rules = run_ssh("sudo ufw status verbose")
        evidence.append(f"{ufw_rules}\n")

        # 4. Port Privacy Verification
        is_pg_blocked = "5432/tcp                   DENY IN" in ufw_rules
        is_redis_blocked = "6379/tcp                   DENY IN" in ufw_rules
        is_http_allowed = "80/tcp                     ALLOW IN" in ufw_rules
        is_https_allowed = "443/tcp                    ALLOW IN" in ufw_rules
        is_ssh_allowed = "22/tcp                     ALLOW IN" in ufw_rules

        evidence.append(f"Port 22/tcp (SSH) Allowed: {is_ssh_allowed}")
        evidence.append(f"Port 80/tcp (HTTP) Allowed: {is_http_allowed}")
        evidence.append(f"Port 443/tcp (HTTPS) Allowed: {is_https_allowed}")
        evidence.append(f"Port 5432/tcp (Postgres) Blocked from Internet: {is_pg_blocked}")
        evidence.append(f"Port 6379/tcp (Redis) Blocked from Internet: {is_redis_blocked}\n")

        # 5. External HTTP Health Probe
        evidence.append("--- 5. EXTERNAL HTTP HEALTH PROBE ---")
        try:
            resp = httpx.get(f"http://{HOST}/api/v1/health", timeout=8.0)
            evidence.append(f"Public API Response ({resp.status_code}): {resp.json()}\n")
            public_ok = resp.status_code == 200
        except Exception as e:
            evidence.append(f"Public probe failed: {e}\n")
            public_ok = False

        client.close()
        is_pass = is_pg_blocked and is_redis_blocked and is_http_allowed and public_ok
    except Exception as e:
        evidence.append(f"SSH connection failed: {e}")
        is_pass = False

    status_str = "PASS" if is_pass else "FAIL"
    evidence.append(f"================================================================================")
    evidence.append(f"GATE A10 FINAL VERDICT: {status_str}")
    evidence.append(f"================================================================================")

    final_text = "\n".join(evidence)
    with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
        f.write(final_text)
    print(final_text)

if __name__ == "__main__":
    execute_a10()
