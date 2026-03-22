"""Auth service — signup, login, token management."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt

from app.core.config import get_settings
from app.core.exceptions import ConflictError, NotFoundError, UnauthorizedError, ValidationError
from app.integrations.supabase_client import get_supabase_client, get_service_client
from app.repositories.user_repo import UserProfileRepository, UserRepository

logger = logging.getLogger(__name__)

user_repo = UserRepository()
profile_repo = UserProfileRepository()


async def signup(
    email: str,
    password: str,
    display_name: str,
    role: str = "student",
    organization_id: str | None = None,
) -> dict[str, Any]:
    """Register a new user via Supabase Auth and create the user record."""
    client = get_supabase_client()

    # Sign up through Supabase Auth
    try:
        auth_response = client.auth.sign_up({"email": email, "password": password})
    except Exception as exc:
        logger.error("Supabase auth signup failed: %s", exc)
        raise ValidationError(f"Signup failed: {exc}")

    if not auth_response.user:
        raise ValidationError("Signup failed — no user returned")

    auth_id = str(auth_response.user.id)

    # Determine org — use provided or create a default personal org
    if not organization_id:
        service = get_service_client()
        org_result = service.table("tenants").insert({
            "name": f"{display_name}'s Organization",
            "slug": f"org-{auth_id[:8]}",
        }).execute()
        organization_id = org_result.data[0]["id"]

    # Create the user record
    user = await user_repo.create({
        "organization_id": organization_id,
        "auth_id": auth_id,
        "email": email,
        "display_name": display_name,
        "role": role,
    })

    # Create a profile for students
    if role == "student":
        await profile_repo.create({
            "organization_id": organization_id,
            "user_id": user["id"],
        })

    tokens = _generate_tokens(user)
    return {**tokens, "user": user}


async def login(email: str, password: str) -> dict[str, Any]:
    """Authenticate a user and return tokens."""
    client = get_supabase_client()

    try:
        auth_response = client.auth.sign_in_with_password({"email": email, "password": password})
    except Exception as exc:
        logger.warning("Login failed for %s: %s", email, exc)
        raise UnauthorizedError("Invalid email or password")

    if not auth_response.user:
        raise UnauthorizedError("Invalid email or password")

    auth_id = str(auth_response.user.id)
    user = await user_repo.get_by_auth_id(auth_id)
    if not user:
        raise NotFoundError("User", auth_id)

    if not user.get("is_active", True):
        raise UnauthorizedError("Account is deactivated")

    await user_repo.update_last_login(user["id"])

    tokens = _generate_tokens(user)
    return {**tokens, "user": user}


async def refresh_token(refresh_token: str) -> dict[str, Any]:
    """Validate refresh token and issue new access token."""
    settings = get_settings()
    try:
        payload = jwt.decode(refresh_token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except Exception:
        raise UnauthorizedError("Invalid refresh token")

    if payload.get("type") != "refresh":
        raise UnauthorizedError("Invalid token type")

    user_id = payload.get("sub")
    user = await user_repo.get_by_id(user_id, payload.get("organization_id", ""))
    if not user:
        raise NotFoundError("User", user_id)

    return _generate_tokens(user)


async def get_me(user_id: str, org_id: str) -> dict:
    """Get the current user's full profile."""
    user = await user_repo.get_by_id(user_id, org_id)
    if not user:
        raise NotFoundError("User", user_id)
    return user


async def update_me(user_id: str, org_id: str, data: dict) -> dict:
    """Update the current user's profile."""
    updated = await user_repo.update(user_id, org_id, data)
    if not updated:
        raise NotFoundError("User", user_id)
    return updated


def _generate_tokens(user: dict) -> dict[str, Any]:
    """Generate JWT access and refresh tokens."""
    settings = get_settings()
    now = datetime.now(timezone.utc)

    access_payload = {
        "sub": user["id"],
        "auth_id": user.get("auth_id", ""),
        "email": user.get("email", ""),
        "role": user.get("role", "student"),
        "organization_id": user.get("organization_id", ""),
        "display_name": user.get("display_name", ""),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    }

    refresh_payload = {
        "sub": user["id"],
        "organization_id": user.get("organization_id", ""),
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    }

    access_token = jwt.encode(access_payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    refresh_token = jwt.encode(refresh_payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }
