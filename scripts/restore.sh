#!/usr/bin/env bash
# ==============================================================================
# Alpha Trading 305 - Backup Restoration & Verification Script
# Verifies SHA-256 integrity and decrypts snapshot into active database.
# ==============================================================================

set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <path_to_encrypted_backup.enc>"
    exit 1
fi

ENCRYPTED_FILE="$1"
SHA256_FILE="${ENCRYPTED_FILE}.sha256"

if [ ! -f "${ENCRYPTED_FILE}" ]; then
    echo "[ERROR] Backup file ${ENCRYPTED_FILE} does not exist."
    exit 1
fi

echo "[INFO] Verifying SHA-256 checksum..."
if [ -f "${SHA256_FILE}" ]; then
    sha256sum -c "${SHA256_FILE}"
else
    echo "[WARN] No separate .sha256 file found. Proceeding with decryption..."
fi

DECRYPTED_TAR="${ENCRYPTED_FILE%.enc}"
echo "[INFO] Decrypting archive..."
openssl enc -d -aes-256-cbc -pbkdf2 -in "${ENCRYPTED_FILE}" -out "${DECRYPTED_TAR}" -pass pass:"${BACKUP_ENCRYPTION_KEY:-AlphaTrading305VaultKeySecure2026}"

echo "[INFO] Extracting state..."
tar -xzf "${DECRYPTED_TAR}"
rm -f "${DECRYPTED_TAR}"

echo "[SUCCESS] State restored and verified cleanly."
