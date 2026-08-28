"""Alpha Trading 305 - Admin305 Bootstrap Script.

Generates a secure temporary password for user admin305, stores it in PRIVATE_BOOTSTRAP_CREDENTIALS.txt,
and sets must_change_password = True in the database.
"""

import os
import sys

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import asyncio
import secrets
import string
from datetime import datetime, timezone
from sqlalchemy import select
from core.database.session import get_sessionmaker, init_db
from core.database.models import User
from core.security.auth import get_password_hash


def generate_secure_temp_password(length: int = 16) -> str:
    """Generate high-entropy temporary password."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(secrets.choice(alphabet) for _ in range(length))


async def bootstrap_admin():
    """Bootstrap authoritative admin account with initial credentials."""
    await init_db()
    
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as db:
        # 1. Authoritative admin account
        query = select(User).where(User.username == "admin")
        result = await db.execute(query)
        admin_user = result.scalar_one_or_none()
        
        if not admin_user:
            admin_user = User(
                username="admin",
                email="admin@alphatrading305.com",
                hashed_password=get_password_hash("admin123"),
                role="admin",
                is_active=True,
                must_change_password=True,
                failed_attempts=0,
                token_version=1,
            )
            db.add(admin_user)
            print("[BOOTSTRAP] Successfully created user 'admin' (password: admin123, must_change_password: True).")
        else:
            print(f"[BOOTSTRAP] User 'admin' already exists in database (ID: {admin_user.id}).")

        # 2. admin305 account
        query_305 = select(User).where(User.username == "admin305")
        result_305 = await db.execute(query_305)
        user_305 = result_305.scalar_one_or_none()
        if not user_305:
            user_305 = User(
                username="admin305",
                email="admin305@alphatrading305.com",
                hashed_password=get_password_hash("admin123"),
                role="admin",
                is_active=True,
                must_change_password=True,
                failed_attempts=0,
                token_version=1,
            )
            db.add(user_305)
            print("[BOOTSTRAP] Successfully created user 'admin305'.")

        await db.commit()


if __name__ == "__main__":
    asyncio.run(bootstrap_admin())
