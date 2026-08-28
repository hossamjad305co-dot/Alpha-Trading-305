"""Alpha Trading 305 - Relaunch Stack with Release 749d6a0."""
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
COMMIT_SHA = "d3e4540"

def relaunch():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"[SSH] Connecting to {USER}@{HOST}:{PORT}...")
    client.connect(hostname=HOST, port=PORT, username=USER, key_filename=KEY_PATH, timeout=10.0)

    def run_cmd(c: str) -> str:
        _, stdout, stderr = client.exec_command(c, timeout=300)
        return stdout.read().decode("utf-8", errors="backslashreplace").strip()

    relaunch_script = f"""
    set -e
    echo ">>> Stopping old containers..."
    docker rm -f $(docker ps -aq --filter "name=alpha_") 2>/dev/null || true

    echo ">>> Preparing release dir /opt/alpha-trading-305/releases/{COMMIT_SHA}..."
    if [ -f /tmp/release_{COMMIT_SHA}.tar.gz ]; then
        sudo tar -xzf /tmp/release_{COMMIT_SHA}.tar.gz -C /opt/alpha-trading-305/releases/{COMMIT_SHA}
    elif [ -f /tmp/alpha_release_{COMMIT_SHA}.tar.gz ]; then
        sudo tar -xzf /tmp/alpha_release_{COMMIT_SHA}.tar.gz -C /opt/alpha-trading-305/releases/{COMMIT_SHA}
    fi

    cd /opt/alpha-trading-305/releases/{COMMIT_SHA}
    ln -sfn /opt/alpha-trading-305/shared/data data
    ln -sfn /opt/alpha-trading-305/shared/logs logs
    ln -sfn /opt/alpha-trading-305/shared/certs certs
    ln -sfn /opt/alpha-trading-305/shared/backups backups

    if [ -f /opt/alpha-trading-305/shared/.env.prod ]; then
        cp /opt/alpha-trading-305/shared/.env.prod .env
    fi

    echo ">>> Building and starting new production containers..."
    docker compose -f docker-compose.prod.yml up -d --build

    ln -sfn /opt/alpha-trading-305/releases/{COMMIT_SHA} /opt/alpha-trading-305/current

    echo ">>> Waiting 8s for database and services..."
    sleep 8

    echo ">>> Running migrations..."
    docker compose -f docker-compose.prod.yml exec -T api python -m core.database.migrations || true
    echo ">>> Running admin bootstrap..."
    docker compose -f docker-compose.prod.yml exec -T api python scripts/bootstrap_admin.py || true

    echo ">>> Running containers list:"
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    """

    print(run_cmd(relaunch_script))
    client.close()

if __name__ == "__main__":
    relaunch()
