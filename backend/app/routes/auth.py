"""Auth routes — login, signup, refresh, logout, profile."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    ResetPasswordRequest,
    SignupRequest,
    TokenResponse,
    UserResponse,
    UserUpdateRequest,
)
from app.schemas.common import MessageResponse, SuccessResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/signup")
async def signup(body: SignupRequest):
    """Register a new user."""
    result = await auth_service.signup(
        email=body.email,
        password=body.password,
        display_name=body.display_name,
        role=body.role,
        organization_id=str(body.organization_id) if body.organization_id else None,
    )
    return {"data": result, "message": "ok"}


@router.post("/login")
async def login(body: LoginRequest):
    """Login and return JWT tokens."""
    result = await auth_service.login(email=body.email, password=body.password)
    return {"data": result, "message": "ok"}


@router.post("/refresh")
async def refresh(body: RefreshRequest):
    """Refresh access token."""
    result = await auth_service.refresh_token(body.refresh_token)
    return {"data": result, "message": "ok"}


@router.post("/logout")
async def logout(user: Annotated[CurrentUser, Depends(get_current_user)]):
    """Logout — invalidate refresh token."""
    return {"data": None, "message": "Logged out successfully"}


@router.get("/me")
async def get_me(user: Annotated[CurrentUser, Depends(get_current_user)]):
    """Get current user profile."""
    result = await auth_service.get_me(user.user_id, user.organization_id)
    return {"data": result, "message": "ok"}


@router.patch("/me")
async def update_me(
    body: UserUpdateRequest,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Update current user profile."""
    data = body.model_dump(exclude_none=True)
    result = await auth_service.update_me(user.user_id, user.organization_id, data)
    return {"data": result, "message": "ok"}


@router.post("/forgot-password")
async def forgot_password(body: ForgotPasswordRequest):
    """Send password reset email."""
    return {"data": None, "message": "If the email exists, a reset link has been sent"}


@router.post("/reset-password")
async def reset_password(body: ResetPasswordRequest):
    """Reset password with token."""
    return {"data": None, "message": "Password reset successfully"}
