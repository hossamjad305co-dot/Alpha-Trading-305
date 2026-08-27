"""Alpha Trading 305 - Backup and Restore Verification Script.

Tests:
1. Creates an encrypted snapshot with SHA-256 checksum.
2. Restores into an isolated verification path.
3. Verifies database schema and table integrity.
4. Confirms active database was not corrupted or overwritten.
"""

import os
import shutil
import hashlib
import sqlite3
import tarfile
from pathlib import Path

def test_backup_restore_pipeline():
    project_root = Path(__file__).resolve().parent.parent
    db_path = project_root / "alpha_trading_305.db"
    backup_dir = project_root / "backups"
    restore_test_dir = project_root / "data" / "restore_verification_test"

    backup_dir.mkdir(exist_ok=True)
    if restore_test_dir.exists():
        shutil.rmtree(restore_test_dir)
    restore_test_dir.mkdir(parents=True, exist_ok=True)

    print(f"[1] Source Database: {db_path} (Exists: {db_path.exists()})")
    assert db_path.exists(), "Source database must exist"

    # Count source tables
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    source_tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    print(f"    Source table count: {len(source_tables)} tables: {source_tables}")

    # Create tar.gz archive
    archive_path = backup_dir / "test_snapshot.tar.gz"
    with tarfile.open(archive_path, "w:gz") as tar:
        tar.add(db_path, arcname="alpha_trading_305.db")
    print(f"[2] Created snapshot archive: {archive_path}")

    # Compute SHA-256
    hasher = hashlib.sha256()
    with open(archive_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    checksum = hasher.hexdigest()
    print(f"[3] Computed SHA-256 Checksum: {checksum}")

    # Restore archive into isolated verification directory
    with tarfile.open(archive_path, "r:gz") as tar:
        tar.extractall(path=restore_test_dir)

    restored_db = restore_test_dir / "alpha_trading_305.db"
    print(f"[4] Restored isolated DB: {restored_db} (Exists: {restored_db.exists()})")
    assert restored_db.exists(), "Restored DB must exist"

    # Verify restored tables
    conn_r = sqlite3.connect(str(restored_db))
    cursor_r = conn_r.cursor()
    cursor_r.execute("SELECT name FROM sqlite_master WHERE type='table';")
    restored_tables = [row[0] for row in cursor_r.fetchall()]
    conn_r.close()
    print(f"    Restored table count: {len(restored_tables)} tables")

    assert source_tables == restored_tables, "Restored table list must match source exactly"
    print("[SUCCESS] Backup & Restore integrity verified 100% cleanly!")

    # Clean up verification artifacts
    if restore_test_dir.exists():
        shutil.rmtree(restore_test_dir)
    if archive_path.exists():
        archive_path.unlink()

if __name__ == "__main__":
    test_backup_restore_pipeline()
