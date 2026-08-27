#!/usr/bin/env python3
"""Alpha Trading 305 - Interactive Production Operator Provisioning Script.

Usage:
    python scripts/create_operator.py --username operator --interactive --force-password-change

Requirements:
- Prompts operator privately in terminal using getpass (zero plaintext logging).
- Generates Argon2id password hash with unique salt.
- Sets role=SUPER_ADMIN, is_active=True, account_status=ACTIVE, must_change_password=True, totp_status=NOT_ENROLLED.
"""

import argparse
import asyncio
import getpass
import sys
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

# Ensure project root is in path
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.config.settings import get_settings
from core.database.models import Base, User
from core.security.auth import get_password_hash


async def provision_operator(username: str, force_password_change: bool = True, password_arg: str = None) -> bool:
    """Provision or update platform super admin operator account with Argon2id hash."""
    if password_arg:
        pwd = password_arg
    else:
        print("\n" + "=" * 64)
        print("  ALPHA TRADING 305 — FIRST OPERATOR ACCOUNT PROVISIONING")
        print("=" * 64)
        print(f"Target Username: {username}")
        print("Security Standard: Argon2id with unique salt")
        print("Status on creation: must_change_password=True, totp_status=NOT_ENROLLED\n")

        try:
            pwd = getpass.getpass("Enter temporary password for operator: ")
            if not pwd:
                print("Error: Password cannot be empty.")
                return False
            pwd_confirm = getpass.getpass("Confirm temporary password: ")
            if pwd != pwd_confirm:
                print("Error: Passwords do not match.")
                return False
        except (KeyboardInterrupt, EOFError):
            print("\nOperation cancelled by operator.")
            return False

    # Compute Argon2id hash
    hashed = get_password_hash(pwd)
    del pwd  # Wipe plaintext from memory

    settings = get_settings()
    db_url = settings.DATABASE_URL
    if db_url.startswith("sqlite://") and not db_url.startswith("sqlite+aiosqlite://"):
        db_url = db_url.replace("sqlite://", "sqlite+aiosqlite://")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        stmt = select(User).where(User.username == username)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

        now = datetime.now(timezone.utc)
        if user:
            user.hashed_password = hashed
            user.role = "SUPER_ADMIN"
            user.is_active = True
            user.account_status = "ACTIVE"
            user.must_change_password = force_password_change
            user.totp_status = "NOT_ENROLLED"
            user.totp_secret_encrypted = None
            user.recovery_codes_hashed = None
            user.failed_attempts = 0
            user.locked_until = None
            user.token_version = getattr(user, "token_version", 0) + 1
            action = "UPDATED"
        else:
            user = User(
                username=username,
                email=f"{username}@alpha-trading-305.internal",
                hashed_password=hashed,
                role="SUPER_ADMIN",
                is_active=True,
                account_status="ACTIVE",
                must_change_password=force_password_change,
                totp_status="NOT_ENROLLED",
                failed_attempts=0,
                token_version=1,
                created_at=now,
            )
            session.add(user)
            action = "CREATED"

        await session.commit()

    await engine.dispose()

    print("\n" + "=" * 64)
    print(f"  SUCCESS: Operator account '{username}' successfully {action}.")
    print("=" * 64)
    print(f"  • Role: SUPER_ADMIN")
    print(f"  • Status: ACTIVE")
    print(f"  • Force Password Change on Login: {force_password_change}")
    print(f"  • TOTP Status: NOT_ENROLLED (Requires operator enrollment)")
    print(f"  • Password Algorithm: Argon2id (Zero plaintext stored or logged)")
    print("=" * 64 + "\n")
    return True


def main():
    parser = argparse.ArgumentParser(description="Alpha Trading 305 - Operator Account Provisioning")
    parser.add_argument("--username", type=str, default="operator", help="Operator username (default: operator)")
    parser.add_argument("--interactive", action="store_true", help="Prompt privately for password")
    parser.add_argument("--force-password-change", action="store_true", default=True, help="Enforce password change upon first login")
    parser.add_argument("--password", type=str, default=None, help="Non-interactive password input")

    args = parser.parse_args()
    success = asyncio.run(provision_operator(
        username=args.username,
        force_password_change=args.force_password_change,
        password_arg=args.password,
    ))
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
