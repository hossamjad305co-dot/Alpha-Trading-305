"""Alpha Trading 305 - AES-256-GCM Encrypted Secret Vault."""

import base64
import hashlib
import json
import os
from typing import Any, Dict, Optional
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from core.config.settings import get_settings


class SecretVault:
    """Provides authenticated AES-256-GCM encryption and decryption for API secrets and credentials."""

    def __init__(self, master_key: Optional[str] = None):
        settings = get_settings()
        raw_key = master_key or settings.VAULT_ENCRYPTION_KEY
        if settings.APP_ENV.lower() == "production" and (not raw_key or raw_key == "alpha305-vault-aes-key-32chars!!"):
            raise RuntimeError(
                "CRITICAL SECURITY VIOLATION: Production environment requires a dedicated, non-default VAULT_ENCRYPTION_KEY."
            )
        if not raw_key:
            raise ValueError("Vault master encryption key cannot be empty.")
        # Derive fixed 256-bit (32-byte) key using SHA-256
        self._key = hashlib.sha256(raw_key.encode("utf-8")).digest()
        self._aesgcm = AESGCM(self._key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext string into base64-encoded payload containing 12-byte nonce + ciphertext + tag."""
        if not plaintext:
            return ""
        nonce = os.urandom(12)  # 96-bit nonce for GCM
        data = plaintext.encode("utf-8")
        ciphertext = self._aesgcm.encrypt(nonce, data, None)
        # Store as base64(nonce + ciphertext)
        combined = nonce + ciphertext
        return base64.b64encode(combined).decode("utf-8")

    def decrypt(self, encrypted_payload: str) -> str:
        """Decrypt base64-encoded payload back to plaintext string."""
        if not encrypted_payload:
            return ""
        try:
            combined = base64.b64decode(encrypted_payload.encode("utf-8"))
            if len(combined) < 13:
                raise ValueError("Encrypted payload too short")
            nonce = combined[:12]
            ciphertext = combined[12:]
            decrypted = self._aesgcm.decrypt(nonce, ciphertext, None)
            return decrypted.decode("utf-8")
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}") from e

    def encrypt_json(self, data: Dict[str, Any]) -> str:
        """Serialize dictionary to JSON and encrypt."""
        return self.encrypt(json.dumps(data))

    def decrypt_json(self, encrypted_payload: str) -> Dict[str, Any]:
        """Decrypt payload and parse JSON dictionary."""
        plaintext = self.decrypt(encrypted_payload)
        if not plaintext:
            return {}
        return json.loads(plaintext)

    @staticmethod
    def mask_secret(secret: Optional[str], visible_chars: int = 4) -> str:
        """Mask a sensitive API key for safe UI display (e.g. sk-12...9a4b)."""
        if not secret:
            return "Not Configured"
        clean = secret.strip()
        if len(clean) <= visible_chars * 2:
            return "••••••••"
        prefix = clean[:visible_chars]
        suffix = clean[-visible_chars:]
        return f"{prefix}••••••••{suffix}"

    _in_memory_store: Dict[str, str] = {}

    def store_secret(self, key: str, plaintext: str) -> str:
        """Encrypt and store secret reference."""
        encrypted = self.encrypt(plaintext)
        self._in_memory_store[key] = encrypted
        return encrypted

    def retrieve_secret(self, key: str) -> Optional[str]:
        """Retrieve and decrypt stored secret reference."""
        encrypted = self._in_memory_store.get(key)
        if not encrypted:
            return None
        return self.decrypt(encrypted)



_vault_instance: Optional[SecretVault] = None


def get_vault() -> SecretVault:
    """Singleton accessor for SecretVault."""
    global _vault_instance
    if _vault_instance is None:
        _vault_instance = SecretVault()
    return _vault_instance


get_vault_crypto = get_vault
get_credential_vault = get_vault


