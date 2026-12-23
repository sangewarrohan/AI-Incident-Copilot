from fastapi import APIRouter, Depends, HTTPException, Response, Request
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.core.database import get_db
from app.core.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, decode_token, get_current_user, get_user_roles,
)
from app.models import User, UserRole, Role

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: str
    password: str
    display_name: str | None = None


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 900
    user: dict


@router.post("/register")
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=req.email, password_hash=hash_password(req.password), display_name=req.display_name)
    db.add(user)
    await db.flush()
    # default role: viewer
    role_result = await db.execute(select(Role).where(Role.name == "viewer"))
    role = role_result.scalar_one_or_none()
    if role:
        db.add(UserRole(user_id=user.id, role_id=role.id))
    await db.commit()
    await db.refresh(user)
    roles = await get_user_roles(user, db)
    token = create_access_token(str(user.id), roles)
    return TokenResponse(access_token=token, user={"id": str(user.id), "email": user.email, "roles": roles})


@router.post("/login")
async def login(req: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")
    roles = await get_user_roles(user, db)
    access = create_access_token(str(user.id), roles)
    refresh = create_refresh_token(str(user.id))
    response.set_cookie(key="refresh_token", value=refresh, httponly=True, samesite="strict", max_age=7 * 86400)
    return TokenResponse(access_token=access, user={"id": str(user.id), "email": user.email, "roles": roles})


@router.post("/refresh")
async def refresh(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(status_code=401, detail="No refresh token")
    payload = decode_token(token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")
    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found")
    roles = await get_user_roles(user, db)
    access = create_access_token(str(user.id), roles)
    new_refresh = create_refresh_token(str(user.id))
    response.set_cookie(key="refresh_token", value=new_refresh, httponly=True, samesite="strict", max_age=7 * 86400)
    return {"access_token": access, "token_type": "bearer", "expires_in": 900}


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("refresh_token")
    return {"status": "ok"}


@router.get("/me")
async def me(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    roles = await get_user_roles(user, db)
    return {"id": str(user.id), "email": user.email, "display_name": user.display_name, "roles": roles}
