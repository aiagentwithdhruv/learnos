"""Knowledge graph repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class KnowledgeGraphNodeRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("knowledge_graph_nodes")

    async def list_by_course(self, course_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("course_id", course_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return result.data or []

    async def get_by_name(self, name: str, org_id: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("name", name)
            .eq("organization_id", org_id)
            .maybe_single()
            .execute()
        )
        return result.data


class KnowledgeGraphEdgeRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("knowledge_graph_edges")

    async def list_by_org(self, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("organization_id", org_id)
            .execute()
        )
        return result.data or []

    async def list_prerequisites(self, node_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("target_node_id", node_id)
            .eq("organization_id", org_id)
            .eq("edge_type", "prerequisite")
            .execute()
        )
        return result.data or []

    async def list_outgoing(self, node_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("source_node_id", node_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return result.data or []
