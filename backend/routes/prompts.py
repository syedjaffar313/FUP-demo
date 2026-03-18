# ============================================================
# /api/prompts — CRUD + ranking
# ============================================================

from fastapi import APIRouter, HTTPException, Query, Depends
from models.prompt import (
    Prompt, PromptCreate, PromptUpdate, PromptOut, AnalyticsOverview,
)
from services.db_service import get_db
from services.ranking import rank_prompts, to_prompt_out
from routes.admin import require_admin
from datetime import datetime

router = APIRouter(prefix="/api/prompts", tags=["Prompts"])


# ── GET /api/prompts ──
@router.get("/", response_model=list[PromptOut])
async def list_prompts(
    sort: str = Query("rank", regex="^(rank|recent|alpha)$"),
    category: str = Query("all"),
):
    """Return all prompts, ranked/sorted. Optionally filter by category."""
    db = get_db()
    items = db.get_all_prompts()

    if category != "all":
        items = [p for p in items if p.get("category") == category]

    ranked = rank_prompts(items, sort)
    return [to_prompt_out(p) for p in ranked]


# ── GET /api/prompts/{id} ──
@router.get("/{prompt_id}", response_model=PromptOut)
async def get_prompt(prompt_id: str):
    """Get a single prompt by ID."""
    db = get_db()
    doc = db.find_prompt_by_id(prompt_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return to_prompt_out(doc)


# ── POST /api/prompts ──
@router.post("/", response_model=PromptOut, status_code=201)
async def create_prompt(body: PromptCreate, _=Depends(require_admin)):
    """Create a new prompt. (Admin only)"""
    db = get_db()
    prompt = Prompt(
        category=body.category,
        question=body.question,
        answer=body.answer,
        daily_relevance=body.daily_relevance,
        follow_ups=body.follow_ups,
    )
    doc = db.create_prompt(prompt)
    return to_prompt_out(doc)


# ── PUT /api/prompts/{id} ──
@router.put("/{prompt_id}", response_model=PromptOut)
async def update_prompt(prompt_id: str, body: PromptUpdate, _=Depends(require_admin)):
    """Update an existing prompt (partial). (Admin only)"""
    db = get_db()
    existing = db.find_prompt_by_id(prompt_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Prompt not found")

    updates = body.model_dump(exclude_none=True)
    updates["updated_at"] = datetime.utcnow().isoformat()

    doc = db.update_prompt(prompt_id, existing["category"], updates)
    return to_prompt_out(doc)


# ── DELETE /api/prompts/{id} ──
@router.delete("/{prompt_id}", status_code=204)
async def delete_prompt(prompt_id: str, _=Depends(require_admin)):
    """Delete a prompt. (Admin only)"""
    db = get_db()
    existing = db.find_prompt_by_id(prompt_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Prompt not found")
    db.delete_prompt(prompt_id, existing["category"])


# ── GET /api/prompts/categories ──
@router.get("/meta/categories", response_model=list[str])
async def list_categories():
    """Return unique category names."""
    db = get_db()
    items = db.get_all_prompts()
    cats = sorted(set(p.get("category", "") for p in items))
    return cats


# ── GET /api/prompts/meta/analytics ──
@router.get("/meta/analytics", response_model=AnalyticsOverview)
async def analytics_overview():
    """Aggregate stats for the dashboard."""
    db = get_db()
    items = db.get_all_prompts()
    total_signals = sum(p.get("clicks", 0) for p in items)

    top = max(items, key=lambda p: p.get("clicks", 0)) if items else None
    categories = sorted(set(p.get("category", "") for p in items))

    return AnalyticsOverview(
        total_prompts=len(items),
        total_signals=total_signals,
        top_prompt=top.get("question") if top else None,
        categories=categories,
    )
