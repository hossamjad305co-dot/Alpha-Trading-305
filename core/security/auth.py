"""Alpha Trading 305 - JWT Authentication & Role-Based Access Control (RBAC)."""

from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from core.config.settings import get_settings

import hashlib
import os

ALGORITHM = "HS256"


class UserRole(str, Enum):
    """Platform access roles."""
    ADMIN = "admin"
    ANALYST = "analyst"
    TRADER = "trader"
    VIEWER = "viewer"


class TokenData(BaseModel):
    """JWT Token payload data."""
    username: Optional[str] = None
    role: UserRole = UserRole.VIEWER
    user_id: Optional[str] = None


try:
    import bcrypt

    def get_password_hash(password: str) -> str:
        """Hash password with bcrypt."""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify raw password against bcrypt or pbkdf2 hash."""
        if hashed_password.startswith("$2b$") or hashed_password.startswith("$2a$"):
            try:

                return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
            except Exception:
                return False
        # Fallback PBKDF2
        try:
            salt_hex, hash_hex = hashed_password.split(":")
            calc = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), bytes.fromhex(salt_hex), 100000).hex()
            return calc == hash_hex
        except Exception:
            return False

except ImportError:
    def get_password_hash(password: str) -> str:
        """Hash password with SHA256 PBKDF2 fallback."""
        salt = os.urandom(16)
        h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
        return f"{salt.hex()}:{h.hex()}"

    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify raw password against pbkdf2 hash."""
        try:
            salt_hex, hash_hex = hashed_password.split(":")
            calc = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), bytes.fromhex(salt_hex), 100000).hex()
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
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> TokenData:
    """Decode and validate JWT access token."""
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role_str: str = payload.get("role", UserRole.VIEWER.value)
        user_id: str = payload.get("user_id")
        if username is None:
            raise ValueError("Token missing subject identifier")
        return TokenData(username=username, role=UserRole(role_str), user_id=user_id)
    except JWTError as e:
        raise ValueError(f"Invalid authentication token: {str(e)}") from e
