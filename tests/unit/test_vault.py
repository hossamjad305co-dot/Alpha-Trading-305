"""Tests for AES-256-GCM Secret Vault."""

import pytest
from core.security.vault import SecretVault


def test_vault_encryption_decryption():
    vault = SecretVault(master_key="test-secure-master-key-32chars!!")
    secret = "sk-proj-super-secret-openai-api-key-999"

    encrypted = vault.encrypt(secret)
    assert encrypted != secret
    assert len(encrypted) > 20

    decrypted = vault.decrypt(encrypted)
    assert decrypted == secret


def test_vault_json_encryption():
    vault = SecretVault(master_key="test-secure-master-key-32chars!!")
    data = {"api_key": "abc12345", "secret": "xyz98765", "env": "paper"}

    encrypted = vault.encrypt_json(data)
    decrypted_data = vault.decrypt_json(encrypted)
    assert decrypted_data == data


def test_secret_masking():
    raw_key = "sk-1234567890abcdef1234567890"
    masked = SecretVault.mask_secret(raw_key, visible_chars=4)
    assert masked.startswith("sk-1")
    assert masked.endswith("7890")
    assert "••••••••" in masked
    assert "1234567890abcdef" not in masked
