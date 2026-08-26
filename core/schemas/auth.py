"""Alpha Trading 305 - Auth Schemas."""

from typing import Optional
from pydantic import BaseModel, Field
from core.security.auth import UserRole


class UserRegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    role: UserRole = UserRole.ANALYST


class UserLoginRequest(BaseModel):
    username: str
    password: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, description="New secure password")


class OAuthLoginRequest(BaseModel):
    provider: str = Field(..., description="google | facebook")
    redirect_uri: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
    role: str
    must_change_password: bool = False
    expires_in: int = 86400


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    role: str
    is_active: bool
    must_change_password: bool = False
    oauth_provider: Optional[str] = None
