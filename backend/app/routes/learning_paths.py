"""Learning path routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user, require_admin_or_instructor, require_student
from app.schemas.learning_paths import (
    GeneratePathRequest,
    LearningPathCreateRequest,
    LearningPathNodeRequest,
    LearningPathUpdateRequest,
)
from app.services import learning_path_service

router = APIRouter(prefix="/learning-paths", tags=["Learning Paths"])


@router.get("")
async def list_paths(user: Annotated[CurrentUser, Depends(get_current_user)]):
    """List learning paths."""
    paths, total = await learning_path_service.path_repo.list_records(user.organization_id)
    return {"data": paths, "total": total, "message": "ok"}


@router.get("/my")
async def my_paths(user: Annotated[CurrentUser, Depends(require_student)]):
    """Get current user's learning paths."""
    paths = await learning_path_service.list_user_paths(user.user_id, user.organization_id)
    return {"data": paths, "message": "ok"}


@router.post("/generate")
async def generate_path(
    body: GeneratePathRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """AI-generate a personalized learning path."""
    path = await learning_path_service.generate_path(
        user_id=user.user_id,
        org_id=user.organization_id,
        goals=body.goals,
        experience_level=body.experience_level,
        role_title=body.role_title,
        time_budget_minutes=body.time_budget_minutes,
    )
    return {"data": path, "message": "ok"}


@router.get("/{path_id}")
async def get_path(
    path_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get learning path detail with nodes."""
    path = await learning_path_service.get_path(path_id, user.organization_id)
    return {"data": path, "message": "ok"}


@router.get("/{path_id}/progress")
async def get_path_progress(
    path_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get progress on a learning path."""
    progress = await learning_path_service.get_path_progress(path_id, user.organization_id)
    return {"data": progress, "message": "ok"}


@router.post("")
async def create_path(
    body: LearningPathCreateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Create a manual learning path."""
    path = await learning_path_service.path_repo.create({
        **body.model_dump(),
        "organization_id": user.organization_id,
        "user_id": user.user_id,
    })
    return {"data": path, "message": "ok"}


@router.patch("/{path_id}")
async def update_path(
    path_id: str,
    body: LearningPathUpdateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Update a learning path."""
    data = body.model_dump(exclude_none=True)
    path = await learning_path_service.path_repo.update(path_id, user.organization_id, data)
    return {"data": path, "message": "ok"}


@router.delete("/{path_id}")
async def delete_path(
    path_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Delete a learning path."""
    await learning_path_service.node_repo.delete_by_path(path_id, user.organization_id)
    await learning_path_service.path_repo.delete(path_id, user.organization_id)
    return {"data": None, "message": "Deleted"}


@router.post("/{path_id}/nodes")
async def add_node(
    path_id: str,
    body: LearningPathNodeRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Add a node to a learning path."""
    node = await learning_path_service.node_repo.create({
        **body.model_dump(),
        "organization_id": user.organization_id,
        "path_id": path_id,
    })
    return {"data": node, "message": "ok"}
