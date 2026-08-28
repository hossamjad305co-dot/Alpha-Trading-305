"""Alpha Trading 305 - Test SSH with id_ed25519."""
import os
import sys
import paramiko

def test_ssh():
    host = "40.160.86.156"
    port = 22
    key_path = os.path.expanduser("~/.ssh/id_ed25519")
    
    users = ["ubuntu", "root", "debian", "admin", "pc"]
    for user in users:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(
                hostname=host,
                port=port,
                username=user,
                key_filename=key_path,
                timeout=6.0,
                look_for_keys=True,
                allow_agent=True,
            )
            print(f"[SUCCESS] Authenticated as '{user}' on {host}:{port} with ed25519 key!")
            
            def run_cmd(c):
                _, stdout, stderr = client.exec_command(c, timeout=10)
                return stdout.read().decode("utf-8", errors="ignore").strip()

            print("OS:", run_cmd("cat /etc/os-release | grep PRETTY_NAME"))
            print("Uptime:", run_cmd("uptime"))
            print("Docker Containers:\n" + (run_cmd("docker ps -a") or "(None)"))
            print("UFW Status:\n" + run_cmd("sudo ufw status || ufw status || echo 'no ufw'"))
            client.close()
            return
        except Exception as e:
            print(f"[-] Failed as '{user}': {e}")

if __name__ == "__main__":
    test_ssh()
