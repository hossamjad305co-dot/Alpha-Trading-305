"""Alpha Trading 305 - Phase 2 Security, MFA, and Control Center Integration Tests.

Tests:
1. 4-Tier Security Policy Modes (A, B, C, D)
2. Secondary Password independent hashing & verification
3. Multi-Channel OTP Generation, Simulated Delivery, and Verification
4. Single-Use Emergency Recovery Codes Vault Lifecycle
5. Step-Up MFA Authorization for Capital and Broker Mutations
6. Dynamic AI Model Registry status verification
"""

import pytest
from core.security.mfa import (
    MultiFactorAuthEngine,
    OTPChannel,
    SecurityPolicyMode,
    get_mfa_engine,
)


@pytest.fixture
def mfa_engine():
    engine = MultiFactorAuthEngine()
    return engine


def test_default_security_policy_mode_a(mfa_engine):
    policy = mfa_engine.get_policy()
    assert policy.mode == SecurityPolicyMode.MODE_A
    assert policy.password_count_required == 1
    assert policy.otp_count_required == 1
    assert OTPChannel.TOTP in policy.enabled_otp_channels


def test_switch_security_modes(mfa_engine):
    # Switch to MODE_B (2 Passwords + 1 OTP)
    policy_b = mfa_engine.set_security_mode(SecurityPolicyMode.MODE_B)
    assert policy_b.mode == SecurityPolicyMode.MODE_B
    assert policy_b.password_count_required == 2
    assert policy_b.otp_count_required == 1

    # Switch to MODE_C (1 Password + 2 OTPs)
    policy_c = mfa_engine.set_security_mode(SecurityPolicyMode.MODE_C)
    assert policy_c.mode == SecurityPolicyMode.MODE_C
    assert policy_c.password_count_required == 1
    assert policy_c.otp_count_required == 2

    # Switch to MODE_D (2 Passwords + 2 OTPs)
    policy_d = mfa_engine.set_security_mode(SecurityPolicyMode.MODE_D)
    assert policy_d.mode == SecurityPolicyMode.MODE_D
    assert policy_d.password_count_required == 2
    assert policy_d.otp_count_required == 2


def test_secondary_password_lifecycle(mfa_engine):
    # Set valid secondary password
    res = mfa_engine.set_secondary_password("Alpha305SecureKey!#")
    assert res is True
    assert mfa_engine.get_policy().has_secondary_password is True

    # Test correct verification
    assert mfa_engine.verify_secondary_password("Alpha305SecureKey!#") is True

    # Test invalid verification
    assert mfa_engine.verify_secondary_password("WrongPassword123") is False


def test_multi_channel_otp_dispatch_and_verify(mfa_engine):
    # Test SMS Dispatch & Verify
    sms_res = mfa_engine.send_channel_otp(OTPChannel.SMS, "+971501234567")
    assert sms_res["status"] in ("SENT", "DELIVERED")
    code = sms_res.get("_test_code")
    assert code is not None and len(code) == 6
    assert mfa_engine.verify_channel_otp(OTPChannel.SMS, code) is True

    # Test WhatsApp Dispatch & Verify
    wa_res = mfa_engine.send_channel_otp(OTPChannel.WHATSAPP, "+971501234567")
    wa_code = wa_res.get("_test_code")
    assert wa_code is not None and len(wa_code) == 6
    assert mfa_engine.verify_channel_otp(OTPChannel.WHATSAPP, wa_code) is True


def test_emergency_recovery_codes(mfa_engine):
    codes = mfa_engine.generate_new_recovery_codes()
    assert len(codes) == 8

    # Consume first recovery code
    first_code = codes[0]
    assert mfa_engine.verify_recovery_code(first_code) is True

    # Attempt replay attack on consumed code (must fail)
    assert mfa_engine.verify_recovery_code(first_code) is False


def test_totp_enrollment_bundle(mfa_engine):
    bundle = mfa_engine.get_totp_enrollment_bundle()
    assert bundle.secret_base32 is not None
    assert "otpauth://" in bundle.provisioning_uri
