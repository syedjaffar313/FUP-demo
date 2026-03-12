# ============================================================
# /api/signals — Click signal tracking
# ============================================================

from fastapi import APIRouter, HTTPException, Request
from models.prompt import Signal, SignalCreate
from services.db_service import get_db
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/api/signals", tags=["Signals"])


# ── POST /api/signals/{prompt_id} ──
@router.post("/{prompt_id}", status_code=201)
@limiter.limit("120/minute")
async def record_signal(request: Request, prompt_id: str, body: SignalCreate = SignalCreate()):
    """
    Record a +1 signal for a prompt.
    Increments the click counter AND stores an analytics event.
    """
    db = get_db()

    # Increment clicks on the prompt document
    updated = db.increment_clicks(prompt_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Prompt not found")

    # Store a signal event for analytics
    signal = Signal(prompt_id=prompt_id, source=body.source)
    db.record_signal(signal)

    return {
        "prompt_id": prompt_id,
        "new_clicks": updated.get("clicks", 0),
        "source": body.source,
    }


# ── GET /api/signals/{prompt_id} ──
@router.get("/{prompt_id}")
async def get_prompt_signals(prompt_id: str):
    """Get all signal events for a prompt (for analytics)."""
    db = get_db()
    signals = db.get_signals_for_prompt(prompt_id)
    return {
        "prompt_id": prompt_id,
        "count": len(signals),
        "signals": signals[:50],  # cap at 50 most recent
    }
