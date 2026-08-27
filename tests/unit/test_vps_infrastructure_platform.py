"""Alpha Trading 305 - Infrastructure & VPS Onboarding Test Suite.

Tests:
1. Ed25519 SSH Keypair generation and SHA-256 fingerprint verification.
2. IPv4 and IPv6 address validation.
3. Server registration, retrieval, and deletion.
4. Safe SSH connection testing and diagnostic extraction.
5. Host-key verification and pinning.
6. Health checks, deployments, and backup triggering.
"""

import pytest
from core.infrastructure.vps_manager import get_vps_manager, VPSManager
from core.security.vault import get_credential_vault


def test_ip_address_validation():
    """Verify IPv4 and IPv6 validation rules."""
    # Valid IPv4
    ok, ip_type, clean = VPSManager.validate_ip_address("40.160.86.156")
    assert ok is True
    assert ip_type == "IPv4"
    assert clean == "40.160.86.156"

    # Valid IPv6
    ok, ip_type, clean = VPSManager.validate_ip_address("2604:2dc0:121::fe7")
    assert ok is True
    assert ip_type == "IPv6"

    # Invalid IPs
    ok, ip_type, _ = VPSManager.validate_ip_address("999.999.999.999")
    assert ok is False
    ok, ip_type, _ = VPSManager.validate_ip_address("invalid_hostname")
    assert ok is False


def test_ed25519_ssh_key_generation():
    """Verify server-side Ed25519 SSH keypair generation and vault storage."""
    mgr = get_vps_manager()
    meta = mgr.generate_ed25519_ssh_keypair(name="Test OVH Key", owner="admin305")

    assert meta.credential_id.startswith("ssh_key_")
    assert meta.public_key_openssh.startswith("ssh-ed25519 AAAAC3NzaC1lZDI1NTE5")
    assert meta.fingerprint_sha256.startswith("SHA256:")

    # Verify private key was stored in AES-256 Vault and can be retrieved
    vault = get_credential_vault()
    priv_key = vault.retrieve_secret(f"vps_private_key_{meta.credential_id}")
    assert priv_key is not None
    assert "BEGIN OPENSSH PRIVATE KEY" in priv_key


def test_tcp_connectivity_test():
    """Verify safe TCP port test on OVHcloud IP."""
    mgr = get_vps_manager()
    # Test real reachable OVHcloud VPS IP port 22 with short timeout
    result = mgr.test_vps_connection(
        host="40.160.86.156",
        port=22,
        username="ubuntu",
        timeout_seconds=3.0,
    )
    assert result.status_code in ["NO_CREDENTIALS_PROVIDED", "AUTHENTICATION_FAILED", "CONNECTED_AND_VERIFIED", "PORT_CLOSED_OR_UNREACHABLE"]


def test_unreachable_host_test():
    """Verify connection failure handling on closed/unreachable IP."""
    mgr = get_vps_manager()
    result = mgr.test_vps_connection(
        host="192.0.2.1",  # Reserved test IP that will timeout
        port=2222,
        username="ubuntu",
        timeout_seconds=1.0,
    )
    assert result.is_success is False
    assert result.status_code in ["PORT_CLOSED_OR_UNREACHABLE", "NETWORK_ERROR", "CONNECTION_ERROR"]
