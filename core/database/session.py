"""Alpha Trading 305 - Asynchronous Database Session Management."""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from core.config.settings import get_settings
from core.database.models import Base

_engine: AsyncEngine | None = None
_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    """Return singleton async engine."""
    global _engine
    if _engine is None:
        settings = get_settings()
        db_url = settings.DATABASE_URL
        # Ensure proper async scheme for sqlite
        if db_url.startswith("sqlite://") and not db_url.startswith("sqlite+aiosqlite://"):
            db_url = db_url.replace("sqlite://", "sqlite+aiosqlite://")
        _engine = create_async_engine(
            db_url,
            echo=settings.DEBUG,
            future=True,
        )
    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    """Return async session factory."""
    global _sessionmaker
    if _sessionmaker is None:
        _sessionmaker = async_sessionmaker(
            bind=get_engine(),
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
            class_=AsyncSession,
        )
    return _sessionmaker


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for yielding database session."""
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


get_db = get_db_session


async def init_db() -> None:
    """Create all database tables on initial startup and automatically migrate schema."""
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        if "sqlite" in str(engine.url):
            try:
                from sqlalchemy import text
                res = await conn.execute(text("PRAGMA table_info(users)"))
                cols = [row[1] for row in res.fetchall()]
                if "account_status" not in cols:
                    await conn.execute(text("ALTER TABLE users ADD COLUMN account_status VARCHAR(50) DEFAULT 'ACTIVE'"))
                if "totp_status" not in cols:
                    await conn.execute(text("ALTER TABLE users ADD COLUMN totp_status VARCHAR(50) DEFAULT 'NOT_ENROLLED'"))
                if "totp_secret_encrypted" not in cols:
                    await conn.execute(text("ALTER TABLE users ADD COLUMN totp_secret_encrypted TEXT"))
                if "recovery_codes_hashed" not in cols:
                    await conn.execute(text("ALTER TABLE users ADD COLUMN recovery_codes_hashed TEXT"))
            except Exception:
                pass
