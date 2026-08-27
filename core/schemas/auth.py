"""Alpha Trading 305 - Auth Schemas."""

from typing import Optional
from pydantic import BaseModel, Field
from core.security.auth import UserRole


class UserRegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    role: str = "viewer"


class UserLoginRequest(BaseModel):
    username: str
    password: str
    totp_code: Optional[str] = None
    recovery_code: Optional[str] = None


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, description="New secure password")


class TOTPEnrollResponse(BaseModel):
    secret_base32: str
    provisioning_uri: str
    qr_code_svg: Optional[str] = None
    status: str = "PENDING_VERIFICATION"


class TOTPVerifyEnrollmentRequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=6, description="6-digit TOTP code")


class TOTPVerifyEnrollmentResponse(BaseModel):
    status: str = "ENROLLED"
    totp_status: str = "ENROLLED"
    recovery_codes: list[str]
    message: str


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
    totp_status: str = "NOT_ENROLLED"
    account_status: str = "ACTIVE"
    expires_in: int = 86400


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    role: str
    is_active: bool
    account_status: str = "ACTIVE"
    must_change_password: bool = False
    totp_status: str = "NOT_ENROLLED"
    oauth_provider: Optional[str] = None
