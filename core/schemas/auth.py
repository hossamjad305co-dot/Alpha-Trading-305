"""Alpha Trading 305 - Auth Schemas."""

from typing import Optional
from pydantic import BaseModel
from core.security.auth import UserRole


class UserRegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    role: UserRole = UserRole.ANALYST


class UserLoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
    role: str


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    role: str
    is_active: bool
