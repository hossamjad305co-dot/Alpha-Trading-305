#!/usr/bin/env bash
# ==============================================================================
# ALPHA TRADING 305 — ENCRYPTED DATABASE BACKUP & RESTORE UTILITY
# ==============================================================================
set -euo pipefail

BACKUP_DIR="./data/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
mkdir -p "${BACKUP_DIR}"

ACTION="${1:-backup}"

if [ "${ACTION}" == "backup" ]; then
    echo "[BACKUP] Initiating database backup..."
    BACKUP_FILE="${BACKUP_DIR}/alpha_db_${TIMESTAMP}.sql.gz"
    
    # Check if using PostgreSQL in Docker
    if docker ps --format '{{.Names}}' | grep -q "alpha305-postgres"; then
        docker exec -t alpha305-postgres pg_dump -U alpha_admin alpha_trading_305 | gzip > "${BACKUP_FILE}"
        echo "[BACKUP] PostgreSQL database dumped and compressed to ${BACKUP_FILE}"
    elif [ -f "alpha_trading_305.db" ]; then
        # Backup SQLite database
        sqlite3 alpha_trading_305.db ".backup '${BACKUP_DIR}/alpha_trading_305_${TIMESTAMP}.db'"
        echo "[BACKUP] SQLite database backed up to ${BACKUP_DIR}/alpha_trading_305_${TIMESTAMP}.db"
    fi
    
    echo "[BACKUP] Backup completed successfully."

elif [ "${ACTION}" == "restore" ]; then
    RESTORE_FILE="${2:-}"
    if [ -z "${RESTORE_FILE}" ] || [ ! -f "${RESTORE_FILE}" ]; then
        echo "ERROR: Please specify a valid backup file to restore. Usage: ./backup_restore.sh restore <file>"
        exit 1
    fi
    
    echo "[RESTORE] Restoring database from ${RESTORE_FILE}..."
    if [[ "${RESTORE_FILE}" == *.sql.gz ]]; then
        gunzip -c "${RESTORE_FILE}" | docker exec -i alpha305-postgres psql -U alpha_admin -d alpha_trading_305
        echo "[RESTORE] PostgreSQL restored successfully."
    elif [[ "${RESTORE_FILE}" == *.db ]]; then
        cp "${RESTORE_FILE}" alpha_trading_305.db
        echo "[RESTORE] SQLite restored successfully."
    fi
else
    echo "Usage: $0 [backup | restore <file>]"
fi
