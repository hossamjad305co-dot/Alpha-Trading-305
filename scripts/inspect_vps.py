"""Alpha Trading 305 - Safe Read-Only VPS Inspector.
Never logs or prints private keys or passwords.
"""

import os
import re
import sys
import paramiko

def inspect():
    host = "40.160.86.156"
    port = 22
    script_path = os.path.join(os.path.dirname(__file__), "test_vps_connect.py")
    if not os.path.exists(script_path):
        print("[-] Credentials script not found.")
        return

    with open(script_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    match = re.search(r'password\s*=\s*["\']([^"\']+)["\']', content)
    if not match:
        print("[-] Password not found in test file.")
        return
    pwd = match.group(1)

    for user in ["ubuntu", "root", "debian", "admin"]:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(
                hostname=host,
                port=port,
                username=user,
                password=pwd,
                timeout=8.0,
                look_for_keys=False,
                allow_agent=False,
            )
            print(f"[SUCCESS] Successfully authenticated as user '{user}' on {host}:{port}")
            
            def run_cmd(c):
                _, stdout, stderr = client.exec_command(c, timeout=10)
                return stdout.read().decode("utf-8", errors="ignore").strip()

            print("\n=== 1. OS & SYSTEM INFO ===")
            print("OS:", run_cmd("cat /etc/os-release | grep PRETTY_NAME"))
            print("Kernel & Arch:", run_cmd("uname -a"))
            print("Uptime:", run_cmd("uptime"))

            print("\n=== 2. HARDWARE RESOURCES ===")
            print("CPU Count:", run_cmd("nproc"))
            print("RAM Info:\n" + run_cmd("free -h"))
            print("Disk Space (/):\n" + run_cmd("df -h /"))

            print("\n=== 3. DOCKER & RUNTIME STATUS ===")
            print("Docker Path:", run_cmd("which docker || echo 'docker not found'"))
            print("Docker Version:", run_cmd("docker --version || echo 'N/A'"))
            print("Docker Compose Version:", run_cmd("docker compose version || echo 'N/A'"))
            print("Running Containers (docker ps -a):\n" + (run_cmd("docker ps -a") or "(None)"))

            print("\n=== 4. OPEN NETWORK PORTS ===")
            print(run_cmd("ss -tulpn || netstat -tulpn || echo 'ss/netstat not available'"))

            print("\n=== 5. SYSTEMD SERVICES ===")
            print(run_cmd("systemctl list-units --type=service --state=running | grep -E 'nginx|fastapi|alpha|postgres|redis|docker' || echo 'No matching services'"))

            print("\n=== 6. APPLICATION DIRECTORIES ===")
            print("/home/ubuntu:\n" + run_cmd("ls -la /home/ubuntu"))
            print("/opt:\n" + run_cmd("ls -la /opt"))
            print("/var/www:\n" + run_cmd("ls -la /var/www || echo 'not found'"))

            print("\n=== 7. CRON & TIMERS ===")
            print(run_cmd("crontab -l || echo 'No user crontab'"))
            print(run_cmd("systemctl list-timers || echo 'No timers'"))

            client.close()
            return user
        except paramiko.AuthenticationException:
            print(f"[AUTH_FAILED] User '{user}'")
        except Exception as e:
            print(f"[ERROR] User '{user}': {e}")
        finally:
            client.close()

if __name__ == "__main__":
    inspect()
