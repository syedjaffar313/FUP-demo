# ============================================================
# /api/chat — AI answer generation + follow-up chat
# ============================================================

from fastapi import APIRouter, HTTPException, Request
from models.prompt import ChatRequest, ChatResponse, ChatBotRequest, ChatBotResponse
from services.db_service import get_db
from services.ai_service import get_ai
from slowapi import Limiter
from slowapi.util import get_remote_address
import logging

logger = logging.getLogger(__name__)
limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/api/chat", tags=["Chat"])


# ── POST /api/chat/answer ──
@router.post("/answer", response_model=ChatResponse)
@limiter.limit("60/minute")
async def generate_answer(request: Request, body: ChatRequest):
    """
    Generate an AI-powered answer for a prompt.
    Called when a user clicks a prompt to get a fresh AI answer.
    """
    db = get_db()
    doc = db.find_prompt_by_id(body.prompt_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Prompt not found")

    ai = get_ai()
    answer = await ai.generate_answer(
        question=doc.get("question", body.question),
        category=doc.get("category", ""),
    )

    return ChatResponse(answer=answer, prompt_id=body.prompt_id)


# ── POST /api/chat/followup ──
@router.post("/followup", response_model=ChatResponse)
@limiter.limit("60/minute")
async def chat_followup(request: Request, body: ChatRequest):
    """
    Handle a follow-up question in the expand/chat mode.
    Uses the original prompt context for coherent conversation.
    """
    db = get_db()
    doc = db.find_prompt_by_id(body.prompt_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Prompt not found")

    ai = get_ai()
    answer = await ai.chat_followup(
        prompt_question=doc.get("question", ""),
        prompt_answer=doc.get("answer", ""),
        user_question=body.question,
    )

    return ChatResponse(answer=answer, prompt_id=body.prompt_id)


# ── POST /api/chat/bot ── (Floating chatbot — free-form, searches DB)
@router.post("/bot", response_model=ChatBotResponse)
@limiter.limit("60/minute")
async def chatbot(request: Request, body: ChatBotRequest):
    """
    General-purpose chatbot that searches the prompt database for
    relevant context and generates a conversational AI answer.
    Not tied to a specific prompt — used by the floating chat widget.
    """
    db = get_db()
    ai = get_ai()

    # Search all prompts for keyword matches to build context
    all_prompts = db.get_all_prompts()
    keywords = body.message.lower().split()
    scored = []
    for p in all_prompts:
        q = p.get("question", "").lower()
        cat = p.get("category", "").lower()
        hits = sum(1 for kw in keywords if kw in q or kw in cat)
        if hits > 0:
            scored.append((hits, p))
    scored.sort(key=lambda x: -x[0])
    top_matches = scored[:5]

    # Build context from matching prompts
    context_parts = []
    related_ids = []
    for _, p in top_matches:
        context_parts.append(f"Q: {p['question']}\nCategory: {p.get('category','')}")
        related_ids.append(p["id"])

    context_str = "\n---\n".join(context_parts) if context_parts else "No specific FAQ matches found."

    # Build message history
    messages = [
        {"role": "system", "content": (
            "You are the Brussels Airlines & United Airlines virtual assistant. "
            "You help travellers with questions about flights, bookings, baggage, check-in, services and travel policies. "
            "Be friendly, concise (2-5 sentences), and professional. "
            "Use plain text — no markdown, no bullet lists. "
            "If you're unsure, direct users to brusselsairlines.com or the Service Center at +32 2 723 23 23.\n\n"
            f"Here are the most relevant FAQ entries from our database for context:\n{context_str}"
        )}
    ]

    # Append conversation history (last 10 messages, roles already validated by Pydantic)
    for msg in body.history[-10:]:
        messages.append({"role": msg.role, "content": msg.content})

    messages.append({"role": "user", "content": body.message})

    try:
        response = ai.client.chat.completions.create(
            model=ai.deployment,
            messages=messages,
            temperature=0.6,
            max_tokens=350,
        )
        reply = response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Chatbot AI failed: {e}")
        reply = "I'd be happy to help! For the most accurate information, please visit brusselsairlines.com or call our Service Center at +32 2 723 23 23."

    return ChatBotResponse(reply=reply, related_prompts=related_ids[:3])