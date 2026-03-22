"""Knowledge graph service — node/edge operations, gap detection."""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

import networkx as nx

from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.knowledge_graph_repo import KnowledgeGraphEdgeRepository, KnowledgeGraphNodeRepository

logger = logging.getLogger(__name__)

node_repo = KnowledgeGraphNodeRepository()
edge_repo = KnowledgeGraphEdgeRepository()


async def list_nodes(org_id: str, type_filter: str | None = None, limit: int = 100, offset: int = 0) -> tuple[list[dict], int]:
    """List knowledge graph nodes."""
    filters = {}
    if type_filter:
        filters["type"] = type_filter
    return await node_repo.list_records(org_id, filters=filters, limit=limit, offset=offset)


async def get_node(node_id: str, org_id: str) -> dict:
    """Get a node with its edges."""
    node = await node_repo.get_by_id(node_id, org_id)
    if not node:
        raise NotFoundError("Knowledge Graph Node", node_id)
    edges = await edge_repo.list_outgoing(node_id, org_id)
    prerequisites = await edge_repo.list_prerequisites(node_id, org_id)
    return {**node, "outgoing_edges": edges, "prerequisites": prerequisites}


async def create_node(data: dict, org_id: str) -> dict:
    """Create a knowledge graph node."""
    existing = await node_repo.get_by_name(data["name"], org_id)
    if existing:
        raise ConflictError(f"Node '{data['name']}' already exists in this organization")
    return await node_repo.create({**data, "organization_id": org_id})


async def update_node(node_id: str, data: dict, org_id: str) -> dict:
    """Update a knowledge graph node."""
    clean = {k: v for k, v in data.items() if v is not None}
    updated = await node_repo.update(node_id, org_id, clean)
    if not updated:
        raise NotFoundError("Knowledge Graph Node", node_id)
    return updated


async def delete_node(node_id: str, org_id: str) -> None:
    """Delete a node and its edges."""
    await node_repo.delete(node_id, org_id)


async def create_edge(data: dict, org_id: str) -> dict:
    """Create a knowledge graph edge."""
    # Validate nodes exist
    source = await node_repo.get_by_id(str(data["source_node_id"]), org_id)
    target = await node_repo.get_by_id(str(data["target_node_id"]), org_id)
    if not source or not target:
        raise NotFoundError("One or both nodes not found")

    # Check for cycles in prerequisite edges
    if data.get("edge_type") == "prerequisite":
        has_cycle = await _would_create_cycle(
            str(data["source_node_id"]), str(data["target_node_id"]), org_id
        )
        if has_cycle:
            raise ConflictError("This edge would create a circular prerequisite dependency")

    return await edge_repo.create({**data, "organization_id": org_id})


async def delete_edge(edge_id: str, org_id: str) -> None:
    """Delete a knowledge graph edge."""
    await edge_repo.delete(edge_id, org_id)


async def get_graph_visualization(org_id: str) -> dict[str, Any]:
    """Get the full graph for visualization."""
    nodes, _ = await node_repo.list_records(org_id, limit=500)
    edges = await edge_repo.list_by_org(org_id)
    return {"nodes": nodes, "edges": edges}


async def detect_gaps(student_id: str, org_id: str) -> dict[str, Any]:
    """Detect knowledge gaps for a student based on assessment mastery."""
    from app.integrations.supabase_client import get_service_client

    client = get_service_client()

    # Get student's assessment scores mapped to knowledge nodes
    answers = (
        client.table("assessment_answers")
        .select("question_id, is_correct, points_earned, assessment_questions(knowledge_node_id)")
        .eq("organization_id", org_id)
        .execute()
    )

    # Build mastery map
    mastery: dict[str, list[float]] = defaultdict(list)
    for answer in (answers.data or []):
        question = answer.get("assessment_questions", {}) or {}
        node_id = question.get("knowledge_node_id")
        if node_id:
            mastery[node_id].append(1.0 if answer.get("is_correct") else 0.0)

    mastery_levels = {
        nid: sum(scores) / len(scores)
        for nid, scores in mastery.items()
    }

    # Identify gaps (mastery < 0.6)
    gap_node_ids = [nid for nid, level in mastery_levels.items() if level < 0.6]

    # Fetch gap node details
    gap_nodes = []
    for nid in gap_node_ids:
        node = await node_repo.get_by_id(nid, org_id)
        if node:
            gap_nodes.append(node)

    return {
        "student_id": student_id,
        "gap_nodes": gap_nodes,
        "mastery_levels": {str(k): round(v, 2) for k, v in mastery_levels.items()},
        "target_nodes": [],
    }


async def get_prerequisites(node_id: str, org_id: str) -> list[dict]:
    """Get the full prerequisite chain for a node (BFS traversal)."""
    visited = set()
    queue = [node_id]
    prereqs = []

    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)

        edges = await edge_repo.list_prerequisites(current, org_id)
        for edge in edges:
            source_id = edge["source_node_id"]
            if source_id not in visited:
                node = await node_repo.get_by_id(source_id, org_id)
                if node:
                    prereqs.append(node)
                    queue.append(source_id)

    return prereqs


async def _would_create_cycle(source_id: str, target_id: str, org_id: str) -> bool:
    """Check if adding source -> target prerequisite would create a cycle."""
    # BFS from target to see if we can reach source
    visited = set()
    queue = [target_id]

    while queue:
        current = queue.pop(0)
        if current == source_id:
            return True
        if current in visited:
            continue
        visited.add(current)

        outgoing = await edge_repo.list_outgoing(current, org_id)
        for edge in outgoing:
            if edge.get("edge_type") == "prerequisite":
                queue.append(edge["target_node_id"])

    return False
