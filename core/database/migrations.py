"""Alpha Trading 305 - Database Migration & Schema Provisioning Engine.

Provides standalone, zero-dependency schema migration, version tracking,
and verification for both SQLite and PostgreSQL databases.
"""

import asyncio
from datetime import datetime, timezone
import logging
from typing import List
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine

from core.config.settings import get_settings
from core.database.models import Base

logger = logging.getLogger("alpha.database.migrations")


async def apply_migrations(engine: AsyncEngine) -> List[str]:
    """Execute declarative schema creation and migration version tracking."""
    applied = []
    async with engine.begin() as conn:
        # 1. Create migration metadata tracking table if not exists
        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS _schema_migrations (
                version VARCHAR(64) PRIMARY KEY,
                description TEXT,
                applied_at TIMESTAMP WITH TIME ZONE
            )
            """)
        )

        # 2. Run all table creations from SQLAlchemy declarative metadata
        await conn.run_sync(Base.metadata.create_all)

        # 3. Record migration version 001 and 002
        versions = [
            ("001_initial_schema", "Core trading, research, and broker models"),
            ("002_control_center_tables", "Control center policies and configuration audit logs"),
        ]

        now = datetime.now(timezone.utc)
        for ver, desc in versions:
            # Check if version already recorded
            res = await conn.execute(
                text("SELECT version FROM _schema_migrations WHERE version = :ver"),
                {"ver": ver},
            )
            if not res.scalars().first():
                await conn.execute(
                    text("INSERT INTO _schema_migrations (version, description, applied_at) VALUES (:ver, :desc, :now)"),
                    {"ver": ver, "desc": desc, "now": now},
                )
                applied.append(ver)

    logger.info(f"Database migrations applied successfully: {applied}")
    return applied


async def verify_schema_integrity(engine: AsyncEngine) -> bool:
    """Verify that all expected tables exist in the target database."""
    expected_tables = {
        "users",
        "credential_references",
        "accounts",
        "strategies",
        "orders",
        "trades",
        "positions",
        "risk_limits",
        "audit_logs",
        "capital_allocation_policies",
        "forex_risk_policies",
        "agent_control_policies",
        "configuration_audit_logs",
        "security_policies",
        "ai_provider_policies",
    }

    async with engine.connect() as conn:
        dialect = engine.dialect.name
        if dialect == "sqlite":
            res = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
        else:
            res = await conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'"))
        existing_tables = set(res.scalars().all())

    missing = expected_tables - existing_tables
    if missing:
        logger.error(f"Missing schema tables: {missing}")
        return False
    return True


async def _run_all() -> None:
    db_url = get_settings().DATABASE_URL
    if db_url.startswith("sqlite://") and not db_url.startswith("sqlite+aiosqlite://"):
        db_url = db_url.replace("sqlite://", "sqlite+aiosqlite://")
    engine = create_async_engine(db_url)
    await apply_migrations(engine)
    valid = await verify_schema_integrity(engine)
    print(f"Schema integrity verified: {valid}")
    await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(_run_all())
