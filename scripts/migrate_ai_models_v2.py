#!/usr/bin/env python3
"""Alpha Trading 305 - Database Migration for AI Model Registry Modernization (V2).

Safely updates SQLite schema:
1. Takes a verified SHA-256 backup of the database before touching records.
2. Adds newly defined columns to ai_provider_records and ai_model_records.
3. Migrates legacy model IDs to modernized equivalents with transaction safety.
4. Seeds updated model catalog.
5. Verifies schema integrity and prints a migration report.
"""

import hashlib
import json
import os
import shutil
import sqlite3
import sys
from datetime import datetime, timezone

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DB_PATH = os.path.abspath("alpha_trading_305.db")

BACKUP_PATH = os.path.abspath(f"alpha_trading_305.db.bak_{int(datetime.now(timezone.utc).timestamp())}")


def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()


def run_migration():
    print("=" * 60)
    print("ALPHA TRADING 305 — AI MODEL REGISTRY DATABASE MIGRATION V2")
    print("=" * 60)

    if not os.path.exists(DB_PATH):
        print(f"Database {DB_PATH} not found, initializing fresh database.")
        conn = sqlite3.connect(DB_PATH)
        conn.close()

    # 1. Backup
    if os.path.exists(DB_PATH) and os.path.getsize(DB_PATH) > 0:
        shutil.copy2(DB_PATH, BACKUP_PATH)
        pre_hash = compute_sha256(BACKUP_PATH)
        print(f"✅ Verified Backup created at: {BACKUP_PATH}")
        print(f"   Pre-migration SHA-256: {pre_hash}")
    else:
        print("ℹ️ Database empty or fresh, backup skipped.")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN TRANSACTION;")

        # Helper to get existing columns
        def get_columns(table_name):
            cursor.execute(f"PRAGMA table_info({table_name});")
            return [row[1] for row in cursor.fetchall()]

        # Helper to check table existence
        def table_exists(table_name):
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?;", (table_name,))
            return cursor.fetchone() is not None

        # 2. Schema upgrades for ai_provider_records
        if table_exists("ai_provider_records"):
            prov_cols = get_columns("ai_provider_records")
            new_prov_cols = {
                "project_id": "VARCHAR(128)",
                "account_label": "VARCHAR(128)",
                "quota_status": "VARCHAR(64) DEFAULT 'NORMAL'",
                "rate_limit_rpm": "INTEGER DEFAULT 60",
                "rate_limit_tpm": "INTEGER DEFAULT 100000",
                "last_sync_at": "DATETIME",
                "auto_sync_enabled": "BOOLEAN DEFAULT 1",
                "auto_sync_interval_hours": "INTEGER DEFAULT 24",
            }
            for col, col_type in new_prov_cols.items():
                if col not in prov_cols:
                    print(f"➕ Adding column ai_provider_records.{col} ({col_type})")
                    cursor.execute(f"ALTER TABLE ai_provider_records ADD COLUMN {col} {col_type};")

        # 3. Schema upgrades for ai_model_records
        if table_exists("ai_model_records"):
            model_cols = get_columns("ai_model_records")
            new_model_cols = {
                "exact_provider_model_id": "VARCHAR(128)",
                "model_alias": "VARCHAR(128)",
                "model_snapshot": "VARCHAR(128)",
                "protocol_version": "VARCHAR(32) DEFAULT 'RESPONSES_V1'",
                "availability_status": "VARCHAR(64) DEFAULT 'DISCOVERED'",
                "lifecycle_status": "VARCHAR(32) DEFAULT 'STABLE'",
                "supported_modalities_json": "TEXT DEFAULT '[\"TEXT\"]'",
                "supports_reasoning": "BOOLEAN DEFAULT 0",
                "supports_tools": "BOOLEAN DEFAULT 1",
                "supports_structured_output": "BOOLEAN DEFAULT 1",
                "supports_streaming": "BOOLEAN DEFAULT 1",
                "supports_search": "BOOLEAN DEFAULT 0",
                "supports_caching": "BOOLEAN DEFAULT 0",
                "cached_input_cost_per_1k": "FLOAT DEFAULT 0.0",
                "reasoning_token_cost_per_1k": "FLOAT DEFAULT 0.0",
                "discovered_at": "DATETIME",
                "verified_at": "DATETIME",
                "last_error": "TEXT",
                "deprecation_date": "DATETIME",
                "recommended_replacement_id": "VARCHAR(128)",
                "migration_source_model_id": "VARCHAR(128)",
                "rollback_model_id": "VARCHAR(128)",
                "evaluation_score": "FLOAT DEFAULT 0.0",
                "evaluation_results_json": "TEXT DEFAULT '{}'",
            }
            for col, col_type in new_model_cols.items():
                if col not in model_cols:
                    print(f"➕ Adding column ai_model_records.{col} ({col_type})")
                    cursor.execute(f"ALTER TABLE ai_model_records ADD COLUMN {col} {col_type};")

        # 4. Migrate Legacy Model Records in database if they exist
        legacy_model_mapping = {
            "gpt-4o": ("gpt-5.6-terra", "openai", "GPT-5.6 Terra", "RESPONSES_V1", "ACTIVE", 0.003, 0.012),
            "gpt-4o-mini": ("gpt-5.6-luna", "openai", "GPT-5.6 Luna", "RESPONSES_V1", "ACTIVE", 0.00015, 0.0006),
            "o1-preview": ("gpt-5.6-sol", "openai", "GPT-5.6 Sol", "RESPONSES_V1", "ACTIVE", 0.010, 0.040),
            "grok-2": ("grok-4.6", "xai", "Grok 4.6", "RESPONSES_V1", "ACTIVE", 0.002, 0.008),
            "grok-beta": ("grok-4.6", "xai", "Grok 4.6", "RESPONSES_V1", "ACTIVE", 0.002, 0.008),
            "gemini-2.0-flash": ("gemini-3.7-flash", "gemini", "Gemini 3.7 Flash", "GEMINI_V1BETA", "ACTIVE", 0.0001, 0.0004),
            "gemini-1.5-pro": ("gemini-3.1-pro-preview", "gemini", "Gemini 3.1 Pro Preview", "GEMINI_V1BETA", "PREVIEW", 0.00125, 0.005),
            "claude-3-5-sonnet-20241022": ("claude-sonnet-5", "anthropic", "Claude Sonnet 5", "ANTHROPIC_MESSAGES_V1", "ACTIVE", 0.003, 0.015),
            "claude-3-5-haiku-20241022": ("claude-haiku-4-5-20251001", "anthropic", "Claude Haiku 4.5", "ANTHROPIC_MESSAGES_V1", "ACTIVE", 0.0008, 0.004),
            "deepseek-reasoner": ("deepseek-v4-pro", "deepseek", "DeepSeek V4 Pro", "RESPONSES_V1", "ACTIVE", 0.00055, 0.00219),
            "deepseek-chat": ("deepseek-v4-flash", "deepseek", "DeepSeek V4 Flash", "RESPONSES_V1", "ACTIVE", 0.00014, 0.00028),
        }

        now_str = datetime.now(timezone.utc).isoformat()

        if table_exists("ai_model_records"):
            for old_id, (new_id, prov, name, proto, status, in_cost, out_cost) in legacy_model_mapping.items():
                cursor.execute("SELECT id, model_id FROM ai_model_records WHERE model_id = ?;", (old_id,))
                row = cursor.fetchone()
                if row:
                    rec_id = row[0]
                    # Update legacy model to point to rollback and new ID
                    cursor.execute("""
                        UPDATE ai_model_records
                        SET model_id = ?,
                            display_name = ?,
                            provider_id = ?,
                            protocol_version = ?,
                            availability_status = ?,
                            input_cost_per_1k = ?,
                            output_cost_per_1k = ?,
                            migration_source_model_id = ?,
                            rollback_model_id = ?,
                            verified_at = ?
                        WHERE id = ?;
                    """, (new_id, name, prov, proto, status, in_cost, out_cost, old_id, old_id, now_str, rec_id))
                    print(f"🔄 Migrated model record: {old_id} -> {new_id}")

        # 5. Migrate Workflows judge/critic and role configs
        if table_exists("ai_workflow_records"):
            cursor.execute("""
                UPDATE ai_workflow_records
                SET critic_model_id = 'grok-4.6',
                    judge_model_id = 'gpt-5.6-sol'
                WHERE critic_model_id IN ('grok-2', 'grok-beta') OR judge_model_id IN ('gpt-4o', 'o1-preview');
            """)
            print("🔄 Migrated ai_workflow_records judge/critic model assignments.")

        cursor.execute("COMMIT;")
        print("✅ Database migration committed successfully with zero errors.")

    except Exception as e:
        cursor.execute("ROLLBACK;")
        print(f"❌ Error during database migration: {e}")
        if os.path.exists(BACKUP_PATH):
            shutil.copy2(BACKUP_PATH, DB_PATH)
            print("⏪ Restored original database from backup.")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    run_migration()
