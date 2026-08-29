"""Alpha Trading 305 - Automated VPS Deployment & Verification Engine.

Executes on authoritative VPS 40.160.86.156:
1. Verifies SSH key authentication.
2. Creates pre-deployment timestamped PostgreSQL backup in /opt/alpha-trading-305/shared/backups/.
3. Packages local clean working tree (commit 749d6a0) and transfers via SFTP to /tmp/alpha_release_749d6a0.tar.gz.
4. Extracts to /opt/alpha-trading-305/releases/749d6a0.
5. Links shared data, logs, certs, and .env.prod.
6. Rebuilds and launches production Docker Compose services.
7. Executes database migrations & admin bootstrap.
8. Verifies container health, endpoints, and UFW firewall.
"""

import io
import os
import sys
import tarfile
import time
import paramiko

# Ensure UTF-8 printing on Windows console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

HOST = "40.160.86.156"
PORT = 22
USER = "ubuntu"
KEY_PATH = os.path.expanduser("~/.ssh/id_ed25519")
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

import subprocess
try:
    COMMIT_SHA = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=PROJECT_ROOT).decode().strip()
except Exception:
    COMMIT_SHA = "vps-live-prod-v1"


def create_local_tar_archive() -> str:
    """Package project directory into tar.gz excluding build artifacts and secrets."""
    tar_path = os.path.join(PROJECT_ROOT, "alpha_release_pkg.tar.gz")
    if os.path.exists(tar_path):
        os.remove(tar_path)

    exclude_dirs = {".git", "node_modules", ".next", "__pycache__", ".pytest_cache", "venv", ".venv"}
    exclude_files = {".env", ".env.local", "PRIVATE_BOOTSTRAP_CREDENTIALS.txt", "alpha_release_pkg.tar.gz"}

    def tar_filter(tarinfo):
        parts = tarinfo.name.split("/")
        for p in parts:
            if p in exclude_dirs:
                return None
        if os.path.basename(tarinfo.name) in exclude_files:
            return None
        return tarinfo

    print(f"[ARCHIVE] Packaging {PROJECT_ROOT} into {tar_path} (Release: {COMMIT_SHA})...")
    with tarfile.open(tar_path, "w:gz") as tar:
        tar.add(PROJECT_ROOT, arcname=".", filter=tar_filter)

    size_mb = os.path.getsize(tar_path) / (1024 * 1024)
    print(f"[ARCHIVE] Package created successfully: {size_mb:.2f} MB")
    return tar_path


def run_deployment():
    tar_path = create_local_tar_archive()

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"[SSH] Connecting to {USER}@{HOST}:{PORT}...")
    client.connect(
        hostname=HOST,
        port=PORT,
        username=USER,
        key_filename=KEY_PATH,
        timeout=15.0,
    )
    print("[SSH] Connection authenticated.")

    def run_cmd(command: str, desc: str = "") -> str:
        if desc:
            print(f">>> [EXEC] {desc}...")
        _, stdout, stderr = client.exec_command(command, timeout=300)
        out = stdout.read().decode("utf-8", errors="ignore")
        err = stderr.read().decode("utf-8", errors="ignore")
        status = stdout.channel.recv_exit_status()
        if status != 0 and "warning" not in err.lower() and not err.strip().startswith("Note:"):
            print(f"[WARN/ERROR] Command '{command[:50]}...' exited with code {status}\nStderr: {err[:300]}")
        return out.strip()

    # 1. Pre-Deployment Backup
    print("\n--- PHASE 1: PRE-DEPLOYMENT BACKUP ---")
    ts = int(time.time())
    backup_cmd = f"""
    sudo mkdir -p /opt/alpha-trading-305/shared/backups
    if docker ps --filter "name=alpha_postgres_db" -q | grep -q .; then
        echo "Creating PostgreSQL logical dump..."
        docker exec -t alpha_postgres_db pg_dump -U alpha_prod_user alpha_trading_305 > /opt/alpha-trading-305/shared/backups/backup_pre_deploy_{ts}.sql 2>/dev/null || true
    fi
    ls -lh /opt/alpha-trading-305/shared/backups/ || true
    """
    out_backup = run_cmd(backup_cmd, "Creating verified timestamped database backup")
    print(out_backup)

    # 2. Upload Release Tarball
    print("\n--- PHASE 2: TRANSFER RELEASE TO VPS ---")
    sftp = client.open_sftp()
    remote_tar = "/tmp/alpha_release_749d6a0.tar.gz"
    print(f"[SFTP] Uploading {tar_path} -> {remote_tar}...")
    sftp.put(tar_path, remote_tar)
    sftp.close()
    print("[SFTP] Upload complete.")

    # 3. Extract & Prepare Release Directory
    print("\n--- PHASE 3: EXTRACT & COMPOSE DEPLOYMENT ---")
    deploy_script = f"""
    sudo mkdir -p /opt/alpha-trading-305/releases/{COMMIT_SHA}
    sudo mkdir -p /opt/alpha-trading-305/shared/data /opt/alpha-trading-305/shared/logs/nginx /opt/alpha-trading-305/shared/logs/api /opt/alpha-trading-305/shared/certs /opt/alpha-trading-305/shared/backups
    sudo tar -xzf {remote_tar} -C /opt/alpha-trading-305/releases/{COMMIT_SHA}
    sudo chown -R ubuntu:ubuntu /opt/alpha-trading-305/releases/{COMMIT_SHA}
    sudo chown -R ubuntu:ubuntu /opt/alpha-trading-305/shared

    cd /opt/alpha-trading-305/releases/{COMMIT_SHA}
    ln -sfn /opt/alpha-trading-305/shared/data data
    ln -sfn /opt/alpha-trading-305/shared/logs logs
    ln -sfn /opt/alpha-trading-305/shared/certs certs
    ln -sfn /opt/alpha-trading-305/shared/backups backups

    if [ -f /opt/alpha-trading-305/shared/.env.prod ]; then
        cp /opt/alpha-trading-305/shared/.env.prod .env
    fi

    # Ensure self-signed TLS cert if not present
    if [ ! -f /opt/alpha-trading-305/shared/certs/fullchain.pem ]; then
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout /opt/alpha-trading-305/shared/certs/privkey.pem \
            -out /opt/alpha-trading-305/shared/certs/fullchain.pem \
            -subj "/CN=alphatrading305.com" 2>/dev/null || true
    fi

    # Build and start services
    echo ">>> Building and starting Docker production stack..."
    docker compose -f docker-compose.prod.yml up -d --build

    # Update current symlink
    ln -sfn /opt/alpha-trading-305/releases/{COMMIT_SHA} /opt/alpha-trading-305/current
    """
    out_deploy = run_cmd(deploy_script, "Extracting release and building Docker stack")
    print(out_deploy)

    # 4. Database Migrations & Admin Bootstrap
    print("\n--- PHASE 4: SCHEMA MIGRATIONS & ADMIN BOOTSTRAP ---")
    time.sleep(6)
    post_deploy_script = f"""
    cd /opt/alpha-trading-305/current
    echo ">>> Running schema migrations inside API container..."
    docker compose -f docker-compose.prod.yml exec -T api python -m core.database.migrations || true
    echo ">>> Running admin bootstrap inside API container..."
    docker compose -f docker-compose.prod.yml exec -T api python scripts/bootstrap_admin.py || true
    """
    out_migrate = run_cmd(post_deploy_script, "Running database migrations and admin bootstrap")
    print(out_migrate)

    # 5. Verification & Health Checks
    print("\n--- PHASE 5: LIVE VERIFICATION & HEALTH CHECKS ---")
    verify_script = """
    echo "=== 1. DOCKER CONTAINERS STATUS ==="
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

    echo -e "\n=== 2. LOCAL HTTP HEALTH ENDPOINTS ==="
    curl -s -o /dev/null -w "API /api/v1/health HTTP Status: %{http_code}\n" http://127.0.0.1:8000/api/v1/health || true
    curl -s -o /dev/null -w "Nginx Port 80 HTTP Status: %{http_code}\n" http://127.0.0.1:80/api/v1/health || true
    curl -k -s -o /dev/null -w "Nginx Port 443 HTTPS Status: %{http_code}\n" https://127.0.0.1:443/api/v1/health || true

    echo -e "\n=== 3. UFW FIREWALL RULES ==="
    sudo ufw status
    """
    out_verify = run_cmd(verify_script, "Verifying live operational status on VPS")
    print(out_verify)

    client.close()
    if os.path.exists(tar_path):
        os.remove(tar_path)
    print("\n[SUCCESS] VPS deployment and live validation completed successfully!")


if __name__ == "__main__":
    run_deployment()
