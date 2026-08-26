#!/usr/bin/env bash
# ==============================================================================
# Alpha Trading 305 - Automated Encrypted Backup Script
# Creates an AES-256 encrypted snapshot of database and configurations with SHA-256 checksum.
# ==============================================================================

set -euo pipefail

BACKUP_DIR="./backups"
TIMESTAMP=$(date -u +"%Y%m%d_%H%M%S")
BACKUP_NAME="alpha_backup_${TIMESTAMP}.tar.gz"
ENCRYPTED_NAME="${BACKUP_NAME}.enc"

mkdir -p "${BACKUP_DIR}"

echo "[INFO] Creating database and state archive: ${BACKUP_NAME}..."
tar -czf "${BACKUP_DIR}/${BACKUP_NAME}" alpha_trading_305.db data/ logs/ 2>/dev/null || true

echo "[INFO] Encrypting archive with OpenSSL AES-256-CBC..."
openssl enc -aes-256-cbc -salt -pbkdf2 -in "${BACKUP_DIR}/${BACKUP_NAME}" -out "${BACKUP_DIR}/${ENCRYPTED_NAME}" -pass pass:"${BACKUP_ENCRYPTION_KEY:-AlphaTrading305VaultKeySecure2026}"

echo "[INFO] Computing SHA-256 verification hash..."
sha256sum "${BACKUP_DIR}/${ENCRYPTED_NAME}" > "${BACKUP_DIR}/${ENCRYPTED_NAME}.sha256"

# Clean unencrypted raw archive
rm -f "${BACKUP_DIR}/${BACKUP_NAME}"

echo "[SUCCESS] Encrypted backup created successfully: ${BACKUP_DIR}/${ENCRYPTED_NAME}"
cat "${BACKUP_DIR}/${ENCRYPTED_NAME}.sha256"
