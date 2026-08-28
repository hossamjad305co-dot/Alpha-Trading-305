"""Alpha Trading 305 - Gate A04 (Auth & TOTP Lifecycle) Verification Engine."""
import os
import sys
import httpx
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE_FILE = os.path.join(PROJECT_ROOT, "docs", "acceptance", "A04-auth-otp", "a04_auth_otp_evidence.txt")
API_BASE = "http://40.160.86.156/api/v1"

def execute_a04():
    evidence = []
    evidence.append("================================================================================")
    evidence.append("ALPHA TRADING 305 — GATE A04: AUTHENTICATION & TOTP ACCEPTANCE EVIDENCE")
    evidence.append(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    evidence.append(f"Target API: {API_BASE}")
    evidence.append("================================================================================\n")

    # 1. Login with Admin Initial Credentials
    evidence.append("--- 1. ADMIN INITIAL LOGIN (admin / admin123) ---")
    try:
        login_resp = httpx.post(f"{API_BASE}/auth/login", json={"username": "admin", "password": "admin123"}, timeout=10.0)
        evidence.append(f"Login Status: {login_resp.status_code}")
        login_data = login_resp.json()
        evidence.append(f"Login Response: {login_data}")
        token = login_data.get("access_token")
        must_change_pw = login_data.get("must_change_password")
        totp_status = login_data.get("totp_status")
        evidence.append(f"must_change_password flag: {must_change_pw} (MUST BE TRUE)")
        evidence.append(f"totp_status: {totp_status}\n")
    except Exception as e:
        evidence.append(f"Login request failed: {e}\n")
        token = None
        must_change_pw = False

    # 2. Test Invalid Credentials Rejection
    evidence.append("--- 2. INVALID CREDENTIALS REJECTION ---")
    try:
        bad_login = httpx.post(f"{API_BASE}/auth/login", json={"username": "admin", "password": "wrongpassword999"}, timeout=10.0)
        evidence.append(f"Bad Login Status: {bad_login.status_code} (Expected 401)")
        evidence.append(f"Bad Login Response: {bad_login.json()}\n")
        bad_rejected = bad_login.status_code in [400, 401]
    except Exception as e:
        evidence.append(f"Bad login test failed: {e}\n")
        bad_rejected = False

    # 3. Test TOTP Enrollment Endpoint
    evidence.append("--- 3. TOTP RFC 6238 ENROLLMENT INITIATION ---")
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        try:
            totp_resp = httpx.post(f"{API_BASE}/security/otp/generate-totp", headers=headers, timeout=10.0)
            evidence.append(f"TOTP Generate Status: {totp_resp.status_code}")
            totp_data = totp_resp.json()
            has_qr = bool(totp_data.get("qr_code_base64"))
            has_uri = "otpauth://totp" in totp_data.get("otpauth_uri", "") or "otpauth://totp" in totp_data.get("provisioning_uri", "")
            evidence.append(f"Contains provisioning URI (otpauth://totp): {has_uri}")
            evidence.append(f"Contains QR Code Base64: {has_qr}")
            evidence.append(f"Provider Label: {totp_data.get('issuer', 'Alpha Trading 305')}\n")
            totp_ok = totp_resp.status_code == 200 and has_uri
        except Exception as e:
            evidence.append(f"TOTP generate request failed: {e}\n")
            totp_ok = False
    else:
        totp_ok = False

    # 4. Test Invalid OTP Code Rejection
    evidence.append("--- 4. INVALID OTP TOKEN REJECTION ---")
    if token:
        try:
            bad_otp = httpx.post(f"{API_BASE}/security/otp/verify", headers=headers, json={"channel": "TOTP", "code": "000000"}, timeout=10.0)
            evidence.append(f"Invalid OTP Verify Status: {bad_otp.status_code}")
            evidence.append(f"Response: {bad_otp.json()}\n")
            otp_fail_ok = bad_otp.status_code in [400, 401, 422] or bad_otp.json().get("valid") is False
        except Exception as e:
            evidence.append(f"OTP verification test failed: {e}\n")
            otp_fail_ok = False
    else:
        otp_fail_ok = False

    is_pass = (must_change_pw and bad_rejected and totp_ok and otp_fail_ok)
    status_str = "PASS" if is_pass else "FAIL"
    evidence.append(f"================================================================================")
    evidence.append(f"GATE A04 FINAL VERDICT: {status_str}")
    evidence.append(f"================================================================================")

    final_text = "\n".join(evidence)
    with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
        f.write(final_text)
    print(final_text)

if __name__ == "__main__":
    execute_a04()
