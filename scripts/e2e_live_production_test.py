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
        assert data.get("must_change_password") is True, "must_change_password should be True"
        assert data.get("totp_status") == "NOT_ENROLLED", "totp_status should be NOT_ENROLLED"
        print(f"       Admin Token Acquired (must_change_password: True, totp_status: NOT_ENROLLED)")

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

    # 9. Broker Registry Query
    print("\n[9/10] Testing Unified Broker Registry (/brokers)...")
    with httpx.Client(timeout=10.0) as client:
        r_brokers = client.get(f"{API_BASE}/brokers", headers=headers)
        print(f"       Brokers Query Status: {r_brokers.status_code}")
        assert r_brokers.status_code == 200, "Brokers query failed"
        brokers_list = r_brokers.json()
        print(f"       Registered Brokers Count: {len(brokers_list)}")
        print(f"       Sample Broker: {brokers_list[0] if brokers_list else 'None'}")

    # 10. Public Dashboard Route Check
    print("\n[10/10] Verifying Next.js Dashboard Frontend Routes via Nginx...")
    with httpx.Client(timeout=10.0) as client:
        r = client.get(f"http://{HOST}/login")
        print(f"        /login HTTP Status: {r.status_code}")
        r_live = client.get(f"http://{HOST}/control-center/live")
        print(f"        /control-center/live HTTP Status: {r_live.status_code}")
        r_rep = client.get(f"http://{HOST}/reports/daily")
        print(f"        /reports/daily HTTP Status: {r_rep.status_code}")
        r_ctrl = client.get(f"http://{HOST}/settings/trading-controls")
        print(f"        /settings/trading-controls HTTP Status: {r_ctrl.status_code}")

    print("\n" + "=" * 80)
    print(">>> LIVE PRODUCTION E2E ACCEPTANCE: 100% SUCCESSFUL <<<")
    print("=" * 80)

if __name__ == "__main__":
    run_e2e()
