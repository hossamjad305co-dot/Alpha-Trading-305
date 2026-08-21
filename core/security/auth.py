"""Alpha Trading 305 - JWT Authentication & Role-Based Access Control (RBAC)."""

from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from core.config.settings import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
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


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify raw password against bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash password with bcrypt."""
    return pwd_context.hash(password)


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
