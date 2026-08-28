import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(hostname="40.160.86.156", port=22, username="ubuntu", key_filename=r"C:\Users\pc\.ssh\id_ed25519", timeout=10.0)

_, stdout, _ = client.exec_command("ps aux | grep -E 'docker|tar|compose' | grep -v grep")
print("--- RUNNING BUILD PROCESSES ---")
print(stdout.read().decode("utf-8"))

_, stdout, _ = client.exec_command("ls -la /opt/alpha-trading-305/releases")
print("--- RELEASES DIR ---")
print(stdout.read().decode("utf-8"))
