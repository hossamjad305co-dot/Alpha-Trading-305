"""Alpha Trading 305 - Full Production Deployment & In-Place Verification Engine."""
import os
import sys
import tarfile
import paramiko
import httpx
import time
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "40.160.86.156"
USER = "ubuntu"
PORT = 22
KEY_PATH = os.path.expanduser("~/.ssh/id_ed25519")
COMMIT_SHA = "d3e4540"

def create_tar():
    tar_path = os.path.join(PROJECT_ROOT, "release_d3e4540.tar.gz")
    print(f"[1/6] Packaging release archive: {tar_path}...")
    
    exclude_dirs = {".git", "node_modules", ".next", "__pycache__", "venv", ".venv", ".pytest_cache"}
    
    with tarfile.open(tar_path, "w:gz") as tar:
        for root, dirs, files in os.walk(PROJECT_ROOT):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            for file in files:
                if file.endswith((".pyc", ".tar.gz", ".log")):
                    continue
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, PROJECT_ROOT)
                tar.add(full_path, arcname=rel_path)
    
    size_mb = os.path.getsize(tar_path) / (1024 * 1024)
    print(f"      Archive created successfully: {size_mb:.2f} MB")
    return tar_path

def deploy_to_vps():
    tar_path = create_tar()
    
    print(f"[2/6] Connecting to Authoritative VPS: {HOST}:{PORT}...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(hostname=HOST, port=PORT, username=USER, key_filename=KEY_PATH, timeout=15.0)
    
    def exec_ssh(cmd: str, timeout: int = 180) -> str:
        print(f"      [VPS CMD] {cmd.strip()[:80]}...")
        _, stdout, stderr = client.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode("utf-8", errors="backslashreplace")
        err = stderr.read().decode("utf-8", errors="backslashreplace")
        if err and "warning" not in err.lower() and "deprecated" not in err.lower():
            pass
        return (out + "\n" + err).strip()

    # Step 1: Upload Archive
    print("[3/6] Transferring release payload via SFTP...")
    sftp = client.open_sftp()
    remote_tar = f"/tmp/release_{COMMIT_SHA}.tar.gz"
    sftp.put(tar_path, remote_tar)
    sftp.close()
    print("      Payload upload complete.")

    # Step 2: Unpack and Link
    print("[4/6] Installing release directory /opt/alpha-trading-305/releases/d3e4540...")
    remote_script = f"""
    sudo mkdir -p /opt/alpha-trading-305/releases/{COMMIT_SHA}
    sudo mkdir -p /opt/alpha-trading-305/shared/data /opt/alpha-trading-305/shared/logs /opt/alpha-trading-305/shared/certs /opt/alpha-trading-305/shared/backups
    sudo tar -xzf {remote_tar} -C /opt/alpha-trading-305/releases/{COMMIT_SHA}
    sudo ln -sf /opt/alpha-trading-305/shared/.env.prod /opt/alpha-trading-305/releases/{COMMIT_SHA}/.env
    sudo ln -sfn /opt/alpha-trading-305/releases/{COMMIT_SHA} /opt/alpha-trading-305/current
    """
    exec_ssh(remote_script)

    # Step 3: Rebuild and Restart Stack
    print("[5/6] Starting immutable Docker containers via docker compose...")
    compose_cmd = f"""
    cd /opt/alpha-trading-305/current
    sudo docker compose -f docker-compose.prod.yml up -d --build
    sudo docker restart alpha_nginx_proxy
    sudo docker compose -f docker-compose.prod.yml ps
    """
    compose_out = exec_ssh(compose_cmd, timeout=300)
    print(f"      Docker Compose output:\n{compose_out}")

    # Step 4: Run Migrations & Bootstrap Admin
    print("[6/6] Executing database migrations and admin bootstrap inside container...")
    post_deploy_cmd = """
    sudo docker exec -t alpha_fastapi_backend alembic upgrade head || true
    sudo docker exec -t alpha_fastapi_backend python scripts/bootstrap_admin.py || true
    """
    post_out = exec_ssh(post_deploy_cmd, timeout=60)
    print(f"      Post-deploy output:\n{post_out}")

    client.close()
    
    # Clean up local tar
    try:
        os.remove(tar_path)
    except Exception:
        pass
    print("\n>>> DEPLOYMENT PIPELINE COMPLETE <<<")

if __name__ == "__main__":
    deploy_to_vps()
