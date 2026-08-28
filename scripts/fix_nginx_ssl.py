"""Alpha Trading 305 - Ensure SSL Certificates and Start Nginx."""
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

def fix_certs():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"[SSH] Connecting to {USER}@{HOST}:{PORT}...")
    client.connect(hostname=HOST, port=PORT, username=USER, key_filename=KEY_PATH, timeout=10.0)

    def run_cmd(c: str) -> str:
        print(f">>> {c.strip()[:70]}...")
        _, stdout, stderr = client.exec_command(c, timeout=60)
        out = stdout.read().decode("utf-8", errors="backslashreplace")
        err = stderr.read().decode("utf-8", errors="backslashreplace")
        return (out + "\n" + err).strip()

    cert_script = """
    sudo mkdir -p /opt/alpha-trading-305/shared/certs
    if [ ! -f /opt/alpha-trading-305/shared/certs/fullchain.pem ] || [ ! -f /opt/alpha-trading-305/shared/certs/privkey.pem ]; then
        echo ">>> Generating fallback SSL certs..."
        sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout /opt/alpha-trading-305/shared/certs/privkey.pem \
            -out /opt/alpha-trading-305/shared/certs/fullchain.pem \
            -subj "/C=US/ST=State/L=City/O=AlphaTrading305/CN=alphatrading305.com"
    fi
    sudo chmod 644 /opt/alpha-trading-305/shared/certs/fullchain.pem
    sudo chmod 600 /opt/alpha-trading-305/shared/certs/privkey.pem
    
    cd /opt/alpha-trading-305/current
    sudo docker compose -f docker-compose.prod.yml restart nginx
    sleep 3
    sudo docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    """

    res = run_cmd(cert_script)
    print(res)
    client.close()

if __name__ == "__main__":
    fix_certs()
