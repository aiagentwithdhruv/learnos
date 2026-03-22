"""Knowledge graph routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user, require_admin_or_instructor
from app.schemas.knowledge_graph import KnowledgeEdgeCreateRequest, KnowledgeNodeCreateRequest, KnowledgeNodeUpdateRequest
from app.services import knowledge_graph_service

router = APIRouter(prefix="/knowledge-graph", tags=["Knowledge Graph"])


@router.get("/nodes")
async def list_nodes(
    user: Annotated[CurrentUser, Depends(get_current_user)],
    type: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    """List knowledge graph nodes."""
    nodes, total = await knowledge_graph_service.list_nodes(
        user.organization_id, type, limit, offset
    )
    return {"data": nodes, "total": total, "message": "ok"}


@router.get("/nodes/{node_id}")
async def get_node(
    node_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get node detail with edges."""
    node = await knowledge_graph_service.get_node(node_id, user.organization_id)
    return {"data": node, "message": "ok"}


@router.post("/nodes")
async def create_node(
    body: KnowledgeNodeCreateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Create a knowledge graph node."""
    data = body.model_dump()
    if data.get("course_id"):
        data["course_id"] = str(data["course_id"])
    if data.get("lesson_id"):
        data["lesson_id"] = str(data["lesson_id"])
    node = await knowledge_graph_service.create_node(data, user.organization_id)
    return {"data": node, "message": "ok"}


@router.patch("/nodes/{node_id}")
async def update_node(
    node_id: str,
    body: KnowledgeNodeUpdateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Update a node."""
    data = body.model_dump(exclude_none=True)
    node = await knowledge_graph_service.update_node(node_id, data, user.organization_id)
    return {"data": node, "message": "ok"}


@router.delete("/nodes/{node_id}")
async def delete_node(
    node_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Delete a node."""
    await knowledge_graph_service.delete_node(node_id, user.organization_id)
    return {"data": None, "message": "Deleted"}


@router.get("/edges")
async def list_edges(
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """List all edges."""
    from app.repositories.knowledge_graph_repo import KnowledgeGraphEdgeRepository
    edges = await KnowledgeGraphEdgeRepository().list_by_org(user.organization_id)
    return {"data": edges, "message": "ok"}


@router.post("/edges")
async def create_edge(
    body: KnowledgeEdgeCreateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Create a knowledge graph edge."""
    data = body.model_dump()
    data["source_node_id"] = str(data["source_node_id"])
    data["target_node_id"] = str(data["target_node_id"])
    edge = await knowledge_graph_service.create_edge(data, user.organization_id)
    return {"data": edge, "message": "ok"}


@router.delete("/edges/{edge_id}")
async def delete_edge(
    edge_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Delete an edge."""
    await knowledge_graph_service.delete_edge(edge_id, user.organization_id)
    return {"data": None, "message": "Deleted"}


@router.get("/visualize")
async def visualize(
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get full graph data for visualization."""
    graph = await knowledge_graph_service.get_graph_visualization(user.organization_id)
    return {"data": graph, "message": "ok"}


@router.get("/gaps/{student_id}")
async def detect_gaps(
    student_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Detect knowledge gaps for a student."""
    gaps = await knowledge_graph_service.detect_gaps(student_id, user.organization_id)
    return {"data": gaps, "message": "ok"}


@router.get("/prerequisites/{node_id}")
async def get_prerequisites(
    node_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get prerequisite chain for a node."""
    prereqs = await knowledge_graph_service.get_prerequisites(node_id, user.organization_id)
    return {"data": prereqs, "message": "ok"}
