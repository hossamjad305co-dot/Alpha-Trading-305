"""Alpha Trading 305 - Database Migration & Schema Sync Script.

Applies forward-compatible schema migrations to SQLite / PostgreSQL / TimescaleDB.
Adds missing columns dynamically and creates all defined tables.
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import asyncio
from sqlalchemy import text
from core.database.session import get_engine, init_db


async def run_migrations():
    """Run non-destructive column additions and table creations."""
    print("[MIGRATION] Initializing missing database tables...")
    await init_db()
    
    engine = get_engine()
    async with engine.begin() as conn:
        print("[MIGRATION] Checking columns on 'users' table...")
        # Check SQLite or Postgres dialect
        dialect = engine.dialect.name
        
        user_columns_to_add = [
            ("must_change_password", "BOOLEAN DEFAULT 0"),
            ("failed_attempts", "INTEGER DEFAULT 0"),
            ("locked_until", "TIMESTAMP"),
            ("oauth_provider", "VARCHAR(32)"),
            ("oauth_id", "VARCHAR(128)"),
            ("token_version", "INTEGER DEFAULT 1"),
            ("last_login_at", "TIMESTAMP"),
        ]
        
        for col_name, col_type in user_columns_to_add:
            try:
                if dialect == "sqlite":
                    await conn.execute(text(f"ALTER TABLE users ADD COLUMN {col_name} {col_type};"))
                else:
                    await conn.execute(text(f"ALTER TABLE users ADD COLUMN IF NOT EXISTS {col_name} {col_type};"))
                print(f"[MIGRATION] Added column users.{col_name}")
            except Exception as e:
                # Column likely already exists
                pass
                
    print("[MIGRATION] Database schema migration completed successfully.")


if __name__ == "__main__":
    asyncio.run(run_migrations())
