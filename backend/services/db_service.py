# ============================================================
# Cosmos DB Service — NoSQL API
# Handles connection, CRUD for prompts & signals containers
# ============================================================

from azure.cosmos import CosmosClient, PartitionKey, exceptions
from models.prompt import Prompt, Signal
from config import get_settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def _get_cosmos_credential():
    """Use Azure AD (DefaultAzureCredential) for Cosmos DB auth."""
    from azure.identity import DefaultAzureCredential
    return DefaultAzureCredential()


class CosmosService:
    """Thin wrapper around Azure Cosmos DB NoSQL containers."""

    def __init__(self):
        settings = get_settings()
        if settings.cosmos_key:
            logger.info("Using key-based auth for Cosmos DB")
            self.client = CosmosClient(settings.cosmos_endpoint, settings.cosmos_key)
        else:
            logger.info("Using Azure AD auth for Cosmos DB")
            self.client = CosmosClient(settings.cosmos_endpoint, credential=_get_cosmos_credential())
        self.database = self.client.create_database_if_not_exists(settings.cosmos_database)

        # Prompts container — partitioned by category
        self.prompts = self.database.create_container_if_not_exists(
            id=settings.cosmos_container_prompts,
            partition_key=PartitionKey(path="/category"),
            offer_throughput=400,
        )

        # Signals container — partitioned by prompt_id (for per-prompt analytics)
        self.signals = self.database.create_container_if_not_exists(
            id=settings.cosmos_container_signals,
            partition_key=PartitionKey(path="/prompt_id"),
            offer_throughput=400,
        )

    # ─────────────────────────────────────────────
    # Prompts CRUD
    # ─────────────────────────────────────────────
    def get_all_prompts(self) -> list[dict]:
        """Return all prompts, sorted by rank_score descending."""
        query = "SELECT * FROM c ORDER BY c._ts DESC"
        items = list(self.prompts.query_items(query=query, enable_cross_partition_query=True))
        return items

    def get_prompt(self, prompt_id: str, category: str) -> Optional[dict]:
        """Get a single prompt by id + category (partition key)."""
        try:
            return self.prompts.read_item(item=prompt_id, partition_key=category)
        except exceptions.CosmosResourceNotFoundError:
            return None

    def find_prompt_by_id(self, prompt_id: str) -> Optional[dict]:
        """Find prompt by id only (cross-partition query)."""
        query = "SELECT * FROM c WHERE c.id = @id"
        params = [{"name": "@id", "value": prompt_id}]
        items = list(self.prompts.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=True,
        ))
        return items[0] if items else None

    def create_prompt(self, prompt: Prompt) -> dict:
        """Insert a new prompt document."""
        doc = prompt.model_dump()
        return self.prompts.create_item(body=doc)

    def update_prompt(self, prompt_id: str, category: str, updates: dict) -> Optional[dict]:
        """Partial update of a prompt document."""
        existing = self.get_prompt(prompt_id, category)
        if not existing:
            return None
        existing.update(updates)
        return self.prompts.replace_item(item=prompt_id, body=existing)

    def upsert_prompt(self, doc: dict) -> dict:
        """Upsert a full prompt document."""
        return self.prompts.upsert_item(body=doc)

    def delete_prompt(self, prompt_id: str, category: str) -> bool:
        """Delete a prompt."""
        try:
            self.prompts.delete_item(item=prompt_id, partition_key=category)
            return True
        except exceptions.CosmosResourceNotFoundError:
            return False

    def increment_clicks(self, prompt_id: str) -> Optional[dict]:
        """Increment click count by 1 and return updated doc."""
        doc = self.find_prompt_by_id(prompt_id)
        if not doc:
            return None
        doc["clicks"] = doc.get("clicks", 0) + 1
        return self.prompts.replace_item(item=prompt_id, body=doc)

    # ─────────────────────────────────────────────
    # Signals (analytics events)
    # ─────────────────────────────────────────────
    def record_signal(self, signal: Signal) -> dict:
        """Store a click/expand/helpful signal event."""
        doc = signal.model_dump()
        return self.signals.create_item(body=doc)

    def get_signals_for_prompt(self, prompt_id: str) -> list[dict]:
        """Get all signals for a specific prompt."""
        query = "SELECT * FROM c WHERE c.prompt_id = @pid ORDER BY c.timestamp DESC"
        params = [{"name": "@pid", "value": prompt_id}]
        return list(self.signals.query_items(
            query=query,
            parameters=params,
            partition_key=prompt_id,
        ))

    def count_total_signals(self) -> int:
        """Count all signal events."""
        query = "SELECT VALUE COUNT(1) FROM c"
        result = list(self.signals.query_items(query=query, enable_cross_partition_query=True))
        return result[0] if result else 0


# Singleton instance
_db: Optional[CosmosService] = None


def get_db() -> CosmosService:
    global _db
    if _db is None:
        _db = CosmosService()
    return _db
