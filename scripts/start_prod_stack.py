"""Alpha Trading 305 - Precise Production Stack Startup."""
import os
import sys
import paramiko
import time

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

HOST = "40.160.86.156"
PORT = 22
USER = "ubuntu"
KEY_PATH = os.path.expanduser("~/.ssh/id_ed25519")
COMMIT_SHA = "d3e4540"

def start_stack():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"[SSH] Connecting to {USER}@{HOST}:{PORT}...")
    client.connect(hostname=HOST, port=PORT, username=USER, key_filename=KEY_PATH, timeout=10.0)

    def run_cmd(c: str) -> str:
        print(f">>> {c.strip()[:60]}...")
        _, stdout, stderr = client.exec_command(c, timeout=120)
        out = stdout.read().decode("utf-8", errors="backslashreplace")
        err = stderr.read().decode("utf-8", errors="backslashreplace")
        return (out + "\n" + err).strip()

    commands = [
        f"sudo chown -R ubuntu:ubuntu /opt/alpha-trading-305/releases/{COMMIT_SHA}",
        f"sudo cp /opt/alpha-trading-305/shared/.env.prod /opt/alpha-trading-305/releases/{COMMIT_SHA}/.env",
        f"sudo ln -sfn /opt/alpha-trading-305/releases/{COMMIT_SHA} /opt/alpha-trading-305/current",
        f"cd /opt/alpha-trading-305/current && sudo docker compose -f docker-compose.prod.yml up -d",
        "sleep 6",
        "sudo docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'",
        "sudo docker exec -t alpha_fastapi_backend python scripts/bootstrap_admin.py || true",
        "curl -s http://localhost:8000/api/v1/health || true",
    ]

    for cmd in commands:
        res = run_cmd(cmd)
        print(res)

    client.close()

if __name__ == "__main__":
    start_stack()
