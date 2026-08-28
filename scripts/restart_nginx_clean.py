"""Alpha Trading 305 - Ensure Certs & Restart Nginx."""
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

def run():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(hostname=HOST, port=PORT, username=USER, key_filename=KEY_PATH, timeout=10.0)

    cmd = """
    sudo cp -f /opt/alpha-trading-305/shared/certs/* /opt/alpha-trading-305/current/certs/ || true
    sudo docker restart alpha_nginx_proxy
    sleep 3
    sudo docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    """
    _, out, err = client.exec_command(cmd, timeout=30)
    print(out.read().decode())
    print(err.read().decode())
    client.close()

if __name__ == "__main__":
    run()
