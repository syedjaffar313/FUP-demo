# ============================================================
# Cosmos DB Service — NoSQL API
# Handles connection, CRUD for prompts & signals containers
# Optimised: in-memory cache, ID index, async-friendly patterns
# ============================================================

from azure.cosmos import CosmosClient, PartitionKey, exceptions
from azure.cosmos.documents import ConnectionPolicy
from models.prompt import Prompt, Signal
from config import get_settings
from typing import Optional
import logging
import time
import threading

logger = logging.getLogger(__name__)


def _get_cosmos_credential():
    """Use Azure AD auth for Cosmos DB.
    In development: AzureCliCredential (fast, no IMDS timeout).
    In production: DefaultAzureCredential (supports Managed Identity)."""
    settings = get_settings()
    if settings.app_env == "development":
        from azure.identity import AzureCliCredential
        logger.info("Using AzureCliCredential (dev mode)")
        return AzureCliCredential()
    else:
        from azure.identity import DefaultAzureCredential
        return DefaultAzureCredential()


class CosmosService:
    """Thin wrapper around Azure Cosmos DB NoSQL containers.
    
    Performance features:
    - Warm cache on startup (no cold-start penalty on first request)
    - ID-indexed dict for O(1) prompt lookups (no cross-partition queries)
    - Atomic patch for click increments (no read-modify-write race)
    - Connection reuse via singleton pattern
    """

    def __init__(self):
        settings = get_settings()

        if settings.cosmos_key:
            logger.info("Using key-based auth for Cosmos DB")
            self.client = CosmosClient(
                settings.cosmos_endpoint,
                settings.cosmos_key,
            )
        else:
            logger.info("Using Azure AD auth for Cosmos DB")
            self.client = CosmosClient(
                settings.cosmos_endpoint,
                credential=_get_cosmos_credential(),
            )

        # Use get_*_client instead of create_*_if_not_exists
        # (Azure AD data-plane auth may lack control-plane permissions)
        self.database = self.client.get_database_client(settings.cosmos_database)

        # Prompts container — partitioned by category
        self.prompts = self.database.get_container_client(settings.cosmos_container_prompts)

        # Signals container — partitioned by prompt_id (for per-prompt analytics)
        self.signals = self.database.get_container_client(settings.cosmos_container_signals)

        # ── In-memory cache ──
        self._prompts_cache: list[dict] = []
        self._id_index: dict[str, dict] = {}   # id → prompt dict  (O(1) lookup)
        self._cache_ts: float = 0.0
        self._cache_ttl: float = 30.0           # seconds (shorter TTL = fresher data)
        self._cache_lock = threading.Lock()

        # Warm the cache immediately so the first request is instant
        self._warm_cache()

    # ── Cache management ─────────────────────────────────────

    def _warm_cache(self):
        """Pre-load all prompts into memory on startup (with retries for cold start)."""
        max_retries = 3
        for attempt in range(1, max_retries + 1):
            try:
                self._refresh_cache()
                logger.info("Cache warmed — %d prompts ready", len(self._prompts_cache))
                return
            except Exception as e:
                logger.warning("Cache warm-up attempt %d/%d failed: %s", attempt, max_retries, e)
                if attempt < max_retries:
                    time.sleep(2 ** attempt)   # exponential backoff: 2s, 4s
        logger.error("Cache warm-up failed after %d attempts — will retry on first request", max_retries)

    def _refresh_cache(self):
        """Fetch all prompts from Cosmos DB and rebuild caches.
        Uses a simple SELECT * (no ORDER BY) for reliability on cross-partition queries.
        Sorting is handled by the ranking service in Python."""
        query = "SELECT * FROM c"
        items = list(self.prompts.query_items(
            query=query,
            enable_cross_partition_query=True,
            max_item_count=-1,   # ensure all items are fetched, not just one page
        ))
        with self._cache_lock:
            self._prompts_cache = items
            self._id_index = {p["id"]: p for p in items}
            self._cache_ts = time.time()
        logger.info("Refreshed prompts cache — %d items", len(items))

    def _invalidate_cache(self):
        """Clear the prompts cache so the next read hits Cosmos DB."""
        with self._cache_lock:
            self._cache_ts = 0.0

    def _update_cache_item(self, doc: dict):
        """Hot-patch a single item in the cache without a full refresh.
        This keeps the cache accurate between full refreshes."""
        with self._cache_lock:
            self._id_index[doc["id"]] = doc
            self._prompts_cache = [
                doc if p["id"] == doc["id"] else p
                for p in self._prompts_cache
            ]

    # ─────────────────────────────────────────────
    # Prompts CRUD
    # ─────────────────────────────────────────────
    def get_all_prompts(self) -> list[dict]:
        """Return all prompts (cached, auto-refreshes after TTL).
        On error: retries with backoff, then returns stale cache if available."""
        now = time.time()
        if self._prompts_cache and (now - self._cache_ts) < self._cache_ttl:
            return self._prompts_cache

        last_error = None
        for attempt in range(1, 4):   # up to 3 retries
            try:
                self._refresh_cache()
                return self._prompts_cache
            except Exception as e:
                last_error = e
                logger.warning("get_all_prompts attempt %d failed: %s", attempt, e)
                if attempt < 3:
                    time.sleep(min(2 ** attempt, 8))   # backoff: 2s, 4s

        # All retries failed
        if self._prompts_cache:
            logger.warning("All retries failed, serving stale cache (%d items): %s",
                           len(self._prompts_cache), last_error)
            return self._prompts_cache
        raise last_error

    def get_prompt(self, prompt_id: str, category: str) -> Optional[dict]:
        """Get a single prompt by id + category (partition key) — direct point read."""
        try:
            return self.prompts.read_item(item=prompt_id, partition_key=category)
        except exceptions.CosmosResourceNotFoundError:
            return None

    def find_prompt_by_id(self, prompt_id: str) -> Optional[dict]:
        """Find prompt by id — uses in-memory index first (O(1)),
        falls back to a cross-partition query only on cache miss."""
        # Fast path: check the in-memory ID index
        cached = self._id_index.get(prompt_id)
        if cached:
            return cached

        # Slow path: query DB (prompt might have been added by another instance)
        query = "SELECT * FROM c WHERE c.id = @id"
        params = [{"name": "@id", "value": prompt_id}]
        items = list(self.prompts.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=True,
        ))
        if items:
            self._update_cache_item(items[0])
        return items[0] if items else None

    def create_prompt(self, prompt: Prompt) -> dict:
        """Insert a new prompt document."""
        doc = prompt.model_dump()
        result = self.prompts.create_item(body=doc)
        self._invalidate_cache()
        return result

    def update_prompt(self, prompt_id: str, category: str, updates: dict) -> Optional[dict]:
        """Partial update of a prompt document."""
        existing = self.get_prompt(prompt_id, category)
        if not existing:
            return None
        existing.update(updates)
        result = self.prompts.replace_item(item=prompt_id, body=existing)
        self._update_cache_item(result)
        return result

    def upsert_prompt(self, doc: dict) -> dict:
        """Upsert a full prompt document."""
        result = self.prompts.upsert_item(body=doc)
        self._invalidate_cache()
        return result

    def delete_prompt(self, prompt_id: str, category: str) -> bool:
        """Delete a prompt."""
        try:
            self.prompts.delete_item(item=prompt_id, partition_key=category)
            self._invalidate_cache()
            return True
        except exceptions.CosmosResourceNotFoundError:
            return False

    def increment_clicks(self, prompt_id: str) -> Optional[dict]:
        """Increment click count by 1 using Cosmos DB patch (atomic, single RU).
        Falls back to read-modify-write if patch is not supported."""
        doc = self.find_prompt_by_id(prompt_id)
        if not doc:
            return None
        category = doc.get("category", "")

        try:
            # Atomic patch — single operation, no race condition
            from azure.cosmos import _patch_operation as patch_ops
            operations = [
                patch_ops.PatchOperationIncrement("/clicks", 1),
            ]
            result = self.prompts.patch_item(
                item=prompt_id,
                partition_key=category,
                patch_operations=operations,
            )
            self._update_cache_item(result)
            return result
        except Exception as e:
            # Fallback: read-modify-write (for older SDK or unsupported API versions)
            logger.debug("Patch failed, using read-modify-write: %s", e)
            doc["clicks"] = doc.get("clicks", 0) + 1
            result = self.prompts.replace_item(item=prompt_id, body=doc)
            self._update_cache_item(result)
            return result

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
