"""JWT validation, RBAC, and authentication dependencies."""

from __future__ import annotations

import logging
from typing import Annotated, Any

from fastapi import Depends, Header, Request
from jose import JWTError, jwt

from app.core.config import Settings, get_settings
from app.core.exceptions import ForbiddenError, UnauthorizedError

logger = logging.getLogger(__name__)


class CurrentUser:
    """Represents the authenticated user extracted from JWT."""

    def __init__(
        self,
        user_id: str,
        auth_id: str,
        email: str,
        role: str,
        organization_id: str,
        display_name: str = "",
    ) -> None:
        self.user_id = user_id
        self.auth_id = auth_id
        self.email = email
        self.role = role
        self.organization_id = organization_id
        self.display_name = display_name

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_instructor(self) -> bool:
        return self.role == "instructor"

    @property
    def is_student(self) -> bool:
        return self.role == "student"


async def get_current_user(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
    authorization: str = Header(None),
    x_organization_id: str = Header(None, alias="X-Organization-Id"),
) -> CurrentUser:
    """Extract and validate the current user from the JWT token."""
    if not authorization:
        raise UnauthorizedError("Missing Authorization header")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise UnauthorizedError("Invalid authorization scheme. Use: Bearer <token>")

    try:
        payload: dict[str, Any] = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except JWTError as exc:
        logger.warning("JWT decode failed: %s", exc)
        raise UnauthorizedError("Invalid or expired token")

    user_id = payload.get("sub") or payload.get("user_id")
    if not user_id:
        raise UnauthorizedError("Token missing user identifier")

    org_id = x_organization_id or payload.get("organization_id", "")
    if not org_id:
        raise UnauthorizedError("Organization context required")

    return CurrentUser(
        user_id=str(user_id),
        auth_id=payload.get("auth_id", str(user_id)),
        email=payload.get("email", ""),
        role=payload.get("role", "student"),
        organization_id=str(org_id),
        display_name=payload.get("display_name", ""),
    )


class RBACChecker:
    """Dependency that checks the user has one of the allowed roles."""

    def __init__(self, allowed_roles: list[str]) -> None:
        self.allowed_roles = allowed_roles

    async def __call__(self, user: Annotated[CurrentUser, Depends(get_current_user)]) -> CurrentUser:
        if user.role not in self.allowed_roles:
            raise ForbiddenError(
                f"Role '{user.role}' not authorized. Required: {', '.join(self.allowed_roles)}"
            )
        return user


# Convenience dependencies
require_admin = RBACChecker(["admin"])
require_instructor = RBACChecker(["admin", "instructor"])
require_student = RBACChecker(["admin", "instructor", "student"])
require_admin_or_instructor = RBACChecker(["admin", "instructor"])
