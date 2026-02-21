# ============================================================
# Ranking Service — computes prompt ordering
# Formula: total_clicks × daily_relevance
# ============================================================

from models.prompt import PromptOut


def compute_rank_score(clicks: int, daily_relevance: float) -> float:
    """Core ranking formula."""
    return clicks * daily_relevance


def rank_prompts(prompts: list[dict], sort: str = "rank") -> list[dict]:
    """
    Sort prompts by the chosen method.
      - rank   → clicks × daily_relevance  (default, descending)
      - recent → daily_relevance descending (proxy for recency/boost)
      - alpha  → alphabetical by question
    """
    for p in prompts:
        p["rank_score"] = compute_rank_score(
            p.get("clicks", 0),
            p.get("daily_relevance", 1.0),
        )

    if sort == "rank":
        prompts.sort(key=lambda p: p["rank_score"], reverse=True)
    elif sort == "recent":
        prompts.sort(key=lambda p: p.get("daily_relevance", 0), reverse=True)
    elif sort == "alpha":
        prompts.sort(key=lambda p: p.get("question", "").lower())

    return prompts


def to_prompt_out(doc: dict) -> PromptOut:
    """Convert a Cosmos DB document to the API response model."""
    return PromptOut(
        id=doc["id"],
        category=doc.get("category", ""),
        question=doc.get("question", ""),
        answer=doc.get("answer", ""),
        clicks=doc.get("clicks", 0),
        daily_relevance=doc.get("daily_relevance", 1.0),
        rank_score=compute_rank_score(
            doc.get("clicks", 0),
            doc.get("daily_relevance", 1.0),
        ),
        follow_ups=doc.get("follow_ups", []),
        created_at=doc.get("created_at", ""),
        updated_at=doc.get("updated_at", ""),
    )
