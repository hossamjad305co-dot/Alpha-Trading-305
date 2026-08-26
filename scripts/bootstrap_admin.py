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
    """Bootstrap admin305 account."""
    await init_db()
    
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as db:
        query = select(User).where(User.username == "admin305")
        result = await db.execute(query)
        user = result.scalar_one_or_none()
        
        creds_file_path = os.path.join(PROJECT_ROOT, "PRIVATE_BOOTSTRAP_CREDENTIALS.txt")
        
        if not user:
            temp_password = generate_secure_temp_password(16)
            hashed = get_password_hash(temp_password)
            
            user = User(
                username="admin305",
                email="admin305@alpha-trading-305.internal",
                hashed_password=hashed,
                role="admin",
                is_active=True,
                must_change_password=True,
                failed_attempts=0,
                token_version=1,
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            
            content = f"""================================================================================
ALPHA TRADING 305 — PRIVATE TEMPORARY BOOTSTRAP CREDENTIALS
CONFIDENTIAL & OPERATOR ONLY — DO NOT COMMIT OR SHARE
Generated at: {datetime.now(timezone.utc).isoformat()}
================================================================================

Username: admin305
Temporary Password: {temp_password}
Role: admin
Must Change Password on First Login: TRUE

Instructions:
1. Log in to the platform at https://alphatrading305.vercel.app or http://localhost:3000
2. When prompted, change this temporary password to your personal secure password.
3. Once changed, this temporary password will no longer be valid.
================================================================================
"""
            with open(creds_file_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            print(f"[BOOTSTRAP] Successfully created admin305. Temporary credentials written to {creds_file_path}")
        else:
            print(f"[BOOTSTRAP] User admin305 already exists in database (ID: {user.id}).")


if __name__ == "__main__":
    asyncio.run(bootstrap_admin())
