"""Alpha Trading 305 - Live Production Verification & Telemetry Reader."""
import os
import sys
import paramiko

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

HOST = "40.160.86.156"
PORT = 22
USER = "ubuntu"
KEY_PATH = os.path.expanduser("~/.ssh/id_ed25519")


def verify_live_stack():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"[SSH] Connecting to {USER}@{HOST}:{PORT}...")
    client.connect(hostname=HOST, port=PORT, username=USER, key_filename=KEY_PATH, timeout=10.0)

    def run_cmd(c: str) -> str:
        _, stdout, stderr = client.exec_command(c, timeout=60)
        return stdout.read().decode("utf-8", errors="backslashreplace").strip()

    print("\n======================================================================")
    print(">>> 1. DOCKER CONTAINERS STATUS")
    print("======================================================================")
    print(run_cmd("docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'"))

    print("\n======================================================================")
    print(">>> 2. RUN SCHEMA MIGRATIONS & ADMIN BOOTSTRAP")
    print("======================================================================")
    print(run_cmd("cd /opt/alpha-trading-305/current && docker compose -f docker-compose.prod.yml exec -T api python -m core.database.migrations || true"))
    print(run_cmd("cd /opt/alpha-trading-305/current && docker compose -f docker-compose.prod.yml exec -T api python scripts/bootstrap_admin.py || true"))

    print("\n======================================================================")
    print(">>> 3. LOCAL ENDPOINT HTTP HEALTH CHECKS")
    print("======================================================================")
    print("API Health:", run_cmd("curl -s http://127.0.0.1:8000/api/v1/health || true"))
    print("Nginx Port 80 Response:", run_cmd("curl -s -i http://127.0.0.1:80/api/v1/health | head -n 8 || true"))
    print("Nginx Port 443 HTTPS Response:", run_cmd("curl -k -s -i https://127.0.0.1:443/api/v1/health | head -n 8 || true"))

    print("\n======================================================================")
    print(">>> 4. UFW FIREWALL STATUS")
    print("======================================================================")
    print(run_cmd("sudo ufw status verbose"))

    print("\n======================================================================")
    print(">>> 5. RECENT BACKUPS IN SHARED STORAGE")
    print("======================================================================")
    print(run_cmd("ls -lh /opt/alpha-trading-305/shared/backups/ || true"))

    client.close()


if __name__ == "__main__":
    verify_live_stack()
