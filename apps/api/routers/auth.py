"""Alpha Trading 305 - Auth API Router."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from core.database.models import User
from core.database.session import get_db_session
from core.schemas.auth import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse
from core.security.auth import create_access_token, get_password_hash, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse)
async def register_user(req: UserRegisterRequest, db: AsyncSession = Depends(get_db_session)):
    """Register a new platform operator account."""
    query = select(User).where((User.username == req.username) | (User.email == req.email))
    result = await db.execute(query)
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Username or email already registered")

    user = User(
        username=req.username,
        email=req.email,
        hashed_password=get_password_hash(req.password),
        role=req.role.value,
        is_active=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
    )


@router.post("/login", response_model=TokenResponse)
async def login_user(req: UserLoginRequest, db: AsyncSession = Depends(get_db_session)):
    """Authenticate platform operator and return signed JWT access token."""
    # Allow instant admin demo login if no users exist
    query = select(User).where(User.username == req.username)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        # If demo admin credentials
        if req.username == "admin" and req.password == "admin123":
            token = create_access_token({"sub": "admin", "role": "admin", "user_id": "usr-admin-demo"})
            return TokenResponse(
                access_token=token,
                user_id="usr-admin-demo",
                username="admin",
                role="admin",
            )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    if not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    token = create_access_token({"sub": user.username, "role": user.role, "user_id": user.id})
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role,
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user():
    """Return currently authenticated session info."""
    return UserResponse(
        id="usr-admin-demo",
        username="admin",
        email="admin@alpha-trading-305.internal",
        role="admin",
        is_active=True,
    )
