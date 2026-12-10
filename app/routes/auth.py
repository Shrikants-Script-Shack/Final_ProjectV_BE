from fastapi import APIRouter, Depends, HTTPException, Request

from app.models import (
    LoginRequest,
    LoginResponse,
    UserInfo,
    ChangePasswordRequest,
    OrderActionResponse,
)
from app.database import get_collection
from app.auth import verify_password, hash_password, create_token, get_current_user
from app.limiter import limiter
from app.audit import log_login_attempt, log_password_change

router = APIRouter()


@router.post("/auth/login", response_model=LoginResponse)
@limiter.limit("5/minute")
async def login(request: Request, data: LoginRequest):
    users = get_collection("users")
    user = await users.find_one({"email": data.email})
    client_ip = request.client.host if request.client else "unknown"

    if not user or not verify_password(data.password, user["password_hash"]):
        log_login_attempt(data.email, success=False, ip=client_ip)
        raise HTTPException(status_code=401, detail="Invalid email or password")

    log_login_attempt(data.email, success=True, ip=client_ip)
    token = create_token(user["email"])
    return LoginResponse(
        success=True,
        token=token,
        user=UserInfo(
            email=user["email"],
            name=user["name"],
            mobile=user["mobile"],
            company=user.get("company"),
            created_at=(
                user["created_at"].isoformat() if user.get("created_at") else None
            ),
        ),
    )


@router.get("/auth/me", response_model=UserInfo)
async def get_me(user=Depends(get_current_user)):
    return UserInfo(
        email=user["email"],
        name=user["name"],
        mobile=user["mobile"],
        company=user.get("company"),
        created_at=(
            user["created_at"].isoformat() if user.get("created_at") else None
        ),
    )


@router.patch("/auth/change-password", response_model=OrderActionResponse)
@limiter.limit("5/minute")
async def change_password(request: Request, data: ChangePasswordRequest, user=Depends(get_current_user)):
    if not verify_password(data.current_password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    users = get_collection("users")
    await users.update_one(
        {"email": user["email"]},
        {"$set": {"password_hash": hash_password(data.new_password)}},
    )
    client_ip = request.client.host if request.client else "unknown"
    log_password_change(user["email"], ip=client_ip)
    return OrderActionResponse(success=True, message="Password changed successfully")
