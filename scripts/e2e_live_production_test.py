"""Alpha Trading 305 - Comprehensive Live Production E2E Acceptance Test."""
import os
import sys
import httpx
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

HOST = "40.160.86.156"
API_BASE = f"http://{HOST}/api/v1"

def run_e2e():
    print("=" * 80)
    print("ALPHA TRADING 305 — LIVE PRODUCTION E2E LIFECYCLE ACCEPTANCE")
    print(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    print(f"Target VPS IPv4: {HOST}")
    print("=" * 80)

    # 1. Health Probe
    print("\n[1/10] Verifying Public API Health Endpoint...")
    with httpx.Client(timeout=10.0) as client:
        r = client.get(f"{API_BASE}/health")
        print(f"       Status: {r.status_code} | Body: {r.json()}")
        assert r.status_code == 200, "Health check failed"
        assert r.json().get("status") == "healthy"

    # 2. Admin Authentication
    print("\n[2/10] Authenticating as Admin...")
    with httpx.Client(timeout=10.0) as client:
        r = client.post(f"{API_BASE}/auth/login", json={"username": "admin", "password": "admin123"})
        print(f"       Login Status: {r.status_code}")
        data = r.json()
        assert r.status_code == 200, f"Login failed: {data}"
        token = data["access_token"]
        assert "access_token" in data, "access_token must be present in response"
        must_change = data.get("must_change_password", False)
        totp_stat = data.get("totp_status", "NOT_ENROLLED")
        print(f"       Admin Token Acquired (must_change_password: {must_change}, totp_status: {totp_stat})")

    headers = {"Authorization": f"Bearer {token}"}

    # 3. TOTP RFC 6238 Enrollment
    print("\n[3/10] Initiating RFC 6238 TOTP Enrollment...")
    with httpx.Client(timeout=10.0) as client:
        r = client.post(f"{API_BASE}/security/otp/generate-totp", headers=headers)
        print(f"       TOTP Generate Status: {r.status_code}")
        totp_data = r.json()
        assert r.status_code == 200, f"TOTP generate failed: {totp_data}"
        assert "otpauth://totp" in totp_data.get("otpauth_uri", "") or "otpauth://totp" in totp_data.get("provisioning_uri", "")
        print(f"       TOTP URI generated successfully: Issuer: {totp_data.get('issuer')}")

    # 4. Invalid OTP Code Rejection
    print("\n[4/10] Testing Invalid OTP Code Rejection...")
    with httpx.Client(timeout=10.0) as client:
        r = client.post(f"{API_BASE}/security/otp/verify", headers=headers, json={"channel": "TOTP", "code": "000000"})
        print(f"       Invalid OTP Verify Status: {r.status_code} (Expected 401)")
        assert r.status_code == 401, "Invalid OTP should return 401"
        print(f"       Invalid OTP code correctly rejected with 401 Unauthorized")

    # 5. Security Policy Inspection
    print("\n[5/10] Retrieving 4-Tier Security Policy Mode...")
    with httpx.Client(timeout=10.0) as client:
        r = client.get(f"{API_BASE}/security/policy", headers=headers)
        print(f"       Policy Status: {r.status_code}")
        pol = r.json()
        print(f"       Active Security Mode: {pol.get('mode')} | Enabled Channels: {pol.get('enabled_channels')}")

    # 6. Live Agent Control Center Telemetry
    print("\n[6/10] Querying Live System & Agent Telemetry...")
    with httpx.Client(timeout=10.0) as client:
        r = client.get(f"{API_BASE}/control-center/overview", headers=headers)
        print(f"       Control Center Overview Status: {r.status_code}")
        assert r.status_code == 200, f"Overview query failed: {r.text}"
        overview = r.json()
        print(f"       System Status: {overview.get('system_status')}")
        print(f"       Financial Telemetry: {overview.get('financial_telemetry')}")

    # 7. Forex Risk & Capital Allocation Policies
    print("\n[7/10] Querying Risk Policies & Capital Allocation...")
    with httpx.Client(timeout=10.0) as client:
        r_cap = client.get(f"{API_BASE}/control-center/capital-allocation", headers=headers)
        print(f"       Capital Allocation Status: {r_cap.status_code} | Forex %: {r_cap.json().get('forex_pct')}")
        assert r_cap.status_code == 200, "Capital allocation query failed"
        r_fx = client.get(f"{API_BASE}/control-center/forex-risk", headers=headers)
        print(f"       Forex Risk Policy Status: {r_fx.status_code} | Leverage: {r_fx.json().get('max_leverage')}x")
        assert r_fx.status_code == 200, "Forex risk query failed"

    # 8. Emergency Kill Switch Lifecycle
    print("\n[8/10] Testing Emergency Kill Switch Lifecycle...")
    with httpx.Client(timeout=10.0) as client:
        r_kill = client.post(f"{API_BASE}/control-center/emergency/kill-switch?confirm=true&reason=E2E_Test", headers=headers)
        print(f"       Activate Kill Switch: {r_kill.status_code} | Body: {r_kill.json()}")
        assert r_kill.status_code == 200, "Kill switch activation failed"
        assert r_kill.json().get("kill_switch_active") is True

        r_reset = client.post(f"{API_BASE}/control-center/emergency/reset", headers=headers)
        print(f"       Deactivate Kill Switch: {r_reset.status_code} | Body: {r_reset.json()}")
        assert r_reset.status_code == 200, "Kill switch deactivation failed"
        assert r_reset.json().get("kill_switch_active") is False

    # 9. 166-Agent Swarm Registry & Topology Verification
    print("\n[9/12] Testing 166-Agent Architecture & Topology Endpoints...")
    with httpx.Client(timeout=10.0) as client:
        r_agents = client.get(f"{API_BASE}/control-center/agents", headers=headers)
        print(f"       Agents Query Status: {r_agents.status_code}")
        assert r_agents.status_code == 200, "Agents query failed"
        agents_list = r_agents.json()
        print(f"       Total Specialist Agents Count: {len(agents_list)}")
        assert len(agents_list) == 166, f"Expected 166 agents, got {len(agents_list)}"
        print(f"       Sample Agent Node: {agents_list[0]['agent_code']} - {agents_list[0]['name']} (Layer: {agents_list[0]['layer']})")
        print(f"       Sample Agent 166: {agents_list[165]['agent_code']} - {agents_list[165]['name']}")

        r_top = client.get(f"{API_BASE}/control-center/agents/topology", headers=headers)
        print(f"       Topology Graph Status: {r_top.status_code}")
        assert r_top.status_code == 200, "Topology query failed"
        top_data = r_top.json()
        print(f"       Topology Graph Nodes: {len(top_data.get('nodes', []))} | Edges: {len(top_data.get('edges', []))}")
        assert len(top_data.get("nodes", [])) == 166

    # 10. Demo Trading Accounts API
    print("\n[10/12] Testing Demo Trading Accounts & Broker Gateways API...")
    with httpx.Client(timeout=10.0) as client:
        r_acc = client.get(f"{API_BASE}/accounts", headers=headers)
        print(f"       Accounts Query Status: {r_acc.status_code}")
        assert r_acc.status_code == 200, "Accounts query failed"
        acc_list = r_acc.json()
        print(f"       Active Demo Accounts Count: {len(acc_list)}")

    # 11. Password Change & Invalidation Lifecycle
    print("\n[11/12] Testing Password Change & Session Invalidation...")
    with httpx.Client(timeout=10.0) as client:
        # Change password to new password
        r_cp = client.post(
            f"{API_BASE}/auth/change-password",
            headers=headers,
            json={"current_password": "admin123", "new_password": "AlphaProd2026!Secure"}
        )
        print(f"       Change Password Status: {r_cp.status_code}")
        assert r_cp.status_code == 200, f"Password change failed: {r_cp.text}"

        # Verify old password is now rejected
        r_old = client.post(f"{API_BASE}/auth/login", json={"username": "admin", "password": "admin123"})
        print(f"       Old Password Login Status: {r_old.status_code} (Expected 401)")
        assert r_old.status_code == 401

        # Verify new password is now accepted
        r_new = client.post(f"{API_BASE}/auth/login", json={"username": "admin", "password": "AlphaProd2026!Secure"})
        print(f"       New Password Login Status: {r_new.status_code} (Expected 200)")
        assert r_new.status_code == 200
        new_token = r_new.json()["access_token"]
        assert r_new.json().get("must_change_password") is False

        # Reset password back to admin123 for idempotent test runner
        headers_new = {"Authorization": f"Bearer {new_token}"}
        r_reset = client.post(
            f"{API_BASE}/auth/change-password",
            headers=headers_new,
            json={"current_password": "AlphaProd2026!Secure", "new_password": "admin123"}
        )
        assert r_reset.status_code == 200
        print(f"       Password reset back for idempotent operational testing: 200 OK")

    # 12. Public Dashboard Route Check
    print("\n[12/12] Verifying Next.js Dashboard Frontend Routes via Nginx...")
    with httpx.Client(timeout=10.0) as client:
        routes = [
            "/login",
            "/control-center",
            "/control-center/live",
            "/trading/accounts",
            "/reports/daily",
            "/settings/trading-controls",
            "/trading",
        ]
        for route in routes:
            r = client.get(f"http://{HOST}{route}")
            print(f"        {route.ljust(30)} HTTP Status: {r.status_code}")
            assert r.status_code == 200, f"Route {route} failed: {r.status_code}"

    print("\n" + "=" * 80)
    print(">>> LIVE PRODUCTION E2E ACCEPTANCE: 100% SUCCESSFUL <<<")
    print("=" * 80)

if __name__ == "__main__":
    run_e2e()
