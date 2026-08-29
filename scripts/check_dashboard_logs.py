import paramiko
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(hostname="40.160.86.156", port=22, username="ubuntu", key_filename=r"C:\Users\pc\.ssh\id_ed25519", timeout=10.0)

_, stdout, _ = client.exec_command("sudo docker restart alpha_nginx_proxy")
print("--- RESTART NGINX ---")
print(stdout.read().decode("utf-8", errors="replace"))

_, stdout, _ = client.exec_command("curl -s -I http://localhost/login; curl -s -I http://localhost/api/v1/health")
print("--- CURL LOCALHOST CHECK ---")
print(stdout.read().decode("utf-8", errors="replace"))
