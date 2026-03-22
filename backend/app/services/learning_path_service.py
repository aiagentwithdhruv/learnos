"""Learning path service — AI-powered path generation, adaptation."""

from __future__ import annotations

import json
import logging
from typing import Any

from app.core.exceptions import NotFoundError
from app.integrations.openai_client import chat_completion
from app.repositories.audit_repo import AIDecisionLogRepository
from app.repositories.course_repo import CourseRepository
from app.repositories.knowledge_graph_repo import KnowledgeGraphEdgeRepository, KnowledgeGraphNodeRepository
from app.repositories.learning_path_repo import LearningPathNodeRepository, LearningPathRepository

logger = logging.getLogger(__name__)

path_repo = LearningPathRepository()
node_repo = LearningPathNodeRepository()
course_repo = CourseRepository()
kg_node_repo = KnowledgeGraphNodeRepository()
kg_edge_repo = KnowledgeGraphEdgeRepository()
ai_log_repo = AIDecisionLogRepository()


async def generate_path(
    user_id: str,
    org_id: str,
    goals: list[str],
    experience_level: str = "beginner",
    role_title: str | None = None,
    time_budget_minutes: int = 30,
) -> dict:
    """AI-generate a personalized learning path based on goals and profile."""
    # Fetch available courses
    courses, _ = await course_repo.list_published(org_id, limit=100)
    if not courses:
        raise NotFoundError("No courses available to build a path")

    # Fetch knowledge graph for prerequisite ordering
    kg_nodes, _ = await kg_node_repo.list_records(org_id, limit=500)
    kg_edges = await kg_edge_repo.list_by_org(org_id)

    # Build AI prompt
    courses_summary = "\n".join(
        f"- {c['title']} (ID: {c['id']}, Difficulty: {c.get('difficulty', 'unknown')}, Hours: {c.get('estimated_hours', '?')})"
        for c in courses
    )

    prompt = f"""Generate a personalized learning path for a student.

Student Profile:
- Goals: {', '.join(goals)}
- Experience Level: {experience_level}
- Role: {role_title or 'Not specified'}
- Daily time budget: {time_budget_minutes} minutes

Available Courses:
{courses_summary}

Knowledge Graph Nodes: {len(kg_nodes)} concepts available
Knowledge Graph Edges: {len(kg_edges)} prerequisite relationships

Instructions:
1. Select the most relevant courses for the student's goals.
2. Order them by prerequisite requirements and difficulty progression.
3. Mark key milestones (every 3-4 courses).
4. Estimate total completion time.

Return a JSON object with:
{{
  "title": "path title",
  "description": "brief description",
  "estimated_hours": number,
  "nodes": [
    {{"course_id": "uuid", "order_index": 0, "is_milestone": false}},
    ...
  ]
}}

Return ONLY the JSON, no other text."""

    try:
        result = await chat_completion(
            messages=[{"role": "user", "content": prompt}],
            model="gpt-4o",
            temperature=0.5,
            max_tokens=2048,
        )
    except Exception as exc:
        logger.error("Path generation AI call failed: %s", exc)
        # Fallback: create a simple path from available courses sorted by difficulty
        return await _fallback_path_generation(user_id, org_id, goals, courses)

    # Parse AI response
    try:
        ai_response = json.loads(result["content"])
    except (json.JSONDecodeError, KeyError):
        logger.warning("Failed to parse AI path response, using fallback")
        return await _fallback_path_generation(user_id, org_id, goals, courses)

    # Create the learning path
    path = await path_repo.create({
        "organization_id": org_id,
        "user_id": user_id,
        "title": ai_response.get("title", f"Learning Path: {', '.join(goals[:2])}"),
        "description": ai_response.get("description", ""),
        "goal": ", ".join(goals),
        "is_ai_generated": True,
        "estimated_hours": ai_response.get("estimated_hours"),
        "status": "not_started",
    })

    # Create path nodes
    for node_data in ai_response.get("nodes", []):
        await node_repo.create({
            "organization_id": org_id,
            "path_id": path["id"],
            "course_id": node_data.get("course_id"),
            "order_index": node_data.get("order_index", 0),
            "is_milestone": node_data.get("is_milestone", False),
            "status": "not_started",
        })

    # Log AI decision
    await ai_log_repo.log_decision(
        org_id=org_id,
        user_id=user_id,
        agent_type="path_generation",
        model="gpt-4o",
        decision={"goals": goals, "courses_selected": len(ai_response.get("nodes", []))},
        input_tokens=result.get("input_tokens", 0),
        output_tokens=result.get("output_tokens", 0),
        cost_usd=result.get("cost_usd", 0),
        latency_ms=result.get("latency_ms", 0),
    )

    nodes = await node_repo.list_by_path(path["id"], org_id)
    return {**path, "nodes": nodes}


async def _fallback_path_generation(
    user_id: str, org_id: str, goals: list[str], courses: list[dict]
) -> dict:
    """Simple fallback path: sort courses by difficulty."""
    difficulty_order = {"beginner": 0, "intermediate": 1, "advanced": 2, "expert": 3}
    sorted_courses = sorted(courses, key=lambda c: difficulty_order.get(c.get("difficulty", "beginner"), 0))

    path = await path_repo.create({
        "organization_id": org_id,
        "user_id": user_id,
        "title": f"Learning Path: {', '.join(goals[:2])}",
        "goal": ", ".join(goals),
        "is_ai_generated": False,
        "status": "not_started",
    })

    for idx, course in enumerate(sorted_courses[:10]):
        await node_repo.create({
            "organization_id": org_id,
            "path_id": path["id"],
            "course_id": course["id"],
            "order_index": idx,
            "is_milestone": idx % 3 == 2,
            "status": "not_started",
        })

    nodes = await node_repo.list_by_path(path["id"], org_id)
    return {**path, "nodes": nodes}


async def get_path(path_id: str, org_id: str) -> dict:
    """Get a learning path with its nodes."""
    path = await path_repo.get_by_id(path_id, org_id)
    if not path:
        raise NotFoundError("Learning Path", path_id)
    nodes = await node_repo.list_by_path(path_id, org_id)
    return {**path, "nodes": nodes}


async def list_user_paths(user_id: str, org_id: str) -> list[dict]:
    """List paths for a user."""
    return await path_repo.list_by_user(user_id, org_id)


async def get_path_progress(path_id: str, org_id: str) -> dict:
    """Compute progress on a learning path."""
    path = await get_path(path_id, org_id)
    nodes = path.get("nodes", [])
    total = len(nodes)
    completed = sum(1 for n in nodes if n.get("status") == "completed")
    current = next((n for n in nodes if n.get("status") in ("not_started", "in_progress")), None)

    return {
        "path_id": path_id,
        "total_nodes": total,
        "completed_nodes": completed,
        "progress_percentage": (completed / total * 100) if total > 0 else 0,
        "current_node": current,
        "nodes": nodes,
    }
