"""Alpha Trading 305 - JWT Authentication & Role-Based Access Control (RBAC)."""

from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, Optional
from jose import JWTError, jwt
from pydantic import BaseModel
from core.config.settings import get_settings

import hashlib
import os

ALGORITHM = "HS256"


class UserRole(str, Enum):
    """Platform access roles."""
    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "admin"
    ANALYST = "analyst"
    TRADER = "trader"
    VIEWER = "viewer"


from typing import Any, Dict, Optional, Union

class TokenData(BaseModel):
    """JWT Token payload data."""
    username: Optional[str] = None
    role: Union[UserRole, str] = UserRole.VIEWER
    user_id: Optional[str] = None
    token_version: int = 1


def get_password_hash(password: str) -> str:
    """Hash password with Argon2id and unique salt (fallback to PBKDF2/bcrypt if argon2 not present)."""
    try:
        from argon2 import PasswordHasher
        ph = PasswordHasher(time_cost=2, memory_cost=65536, parallelism=1, hash_len=32)
        return ph.hash(password)
    except Exception:
        salt = os.urandom(16)
        h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000)
        return f"{salt.hex()}:{h.hex()}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify raw password against stored hash (Argon2id, bcrypt, or PBKDF2)."""
    if not hashed_password or not plain_password:
        return False
    # Check Argon2 format ($argon2id$ or $argon2i$)
    if hashed_password.startswith("$argon2"):
        try:
            from argon2 import PasswordHasher
            from argon2.exceptions import VerifyMismatchError
            ph = PasswordHasher()
            try:
                return ph.verify(hashed_password, plain_password)
            except VerifyMismatchError:
                return False
        except Exception:
            return False
    # Check bcrypt format if existing
    if hashed_password.startswith("$2b$") or hashed_password.startswith("$2a$"):
        try:
            import bcrypt
            return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
        except Exception:
            return False
    # Check PBKDF2 format
    try:
        parts = hashed_password.split(":")
        if len(parts) != 2:
            return False
        salt_hex, hash_hex = parts
        calc = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), bytes.fromhex(salt_hex), 120000).hex()
        return calc == hash_hex
    except Exception:
        return False


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create signed JWT access token."""
    to_encode = data.copy()
    settings = get_settings()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "token_version": data.get("token_version", 1),
    })
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> TokenData:
    """Decode and validate JWT access token."""
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role_str: str = payload.get("role", UserRole.VIEWER.value)
        user_id: str = payload.get("user_id")
        token_version: int = payload.get("token_version", 1)
        if username is None:
            raise ValueError("Token missing subject identifier")
        return TokenData(
            username=username,
            role=UserRole(role_str),
            user_id=user_id,
            token_version=token_version,
        )
    except JWTError as e:
        raise ValueError(f"Invalid authentication token: {str(e)}") from e
