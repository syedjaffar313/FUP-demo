# ============================================================
# Pydantic models for Prompt, Signal, Chat
# ============================================================

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


# ── Follow-up Q&A pair ──
class FollowUp(BaseModel):
    q: str
    a: str


# ── Prompt document (stored in Cosmos DB) ──
class Prompt(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str
    question: str
    answer: str = ""                         # Seed answer (fallback if AI fails)
    clicks: int = 0                          # Total click signals
    daily_relevance: float = 1.0             # 0.0 – 1.0, decays or boosted by admin
    follow_ups: list[FollowUp] = []          # Pre-seeded follow-up pairs
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

    @property
    def rank_score(self) -> float:
        return self.clicks * self.daily_relevance


# ── Signal event (one per click, stored for analytics) ──
class Signal(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    prompt_id: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    source: str = "click"                    # click | expand | helpful | chat


# ── API request / response schemas ──
class PromptCreate(BaseModel):
    category: str
    question: str
    answer: str = ""
    daily_relevance: float = 1.0
    follow_ups: list[FollowUp] = []


class PromptUpdate(BaseModel):
    category: Optional[str] = None
    question: Optional[str] = None
    answer: Optional[str] = None
    daily_relevance: Optional[float] = None
    follow_ups: Optional[list[FollowUp]] = None


class PromptOut(BaseModel):
    id: str
    category: str
    question: str
    answer: str
    clicks: int
    daily_relevance: float
    rank_score: float
    follow_ups: list[FollowUp]
    created_at: str
    updated_at: str


class SignalCreate(BaseModel):
    source: str = "click"


class ChatRequest(BaseModel):
    question: str
    prompt_id: str


class ChatResponse(BaseModel):
    answer: str
    prompt_id: str


class ChatBotRequest(BaseModel):
    message: str
    history: list[dict] = []   # [{"role":"user"|"assistant","content":"..."}]


class ChatBotResponse(BaseModel):
    reply: str
    related_prompts: list[str] = []   # IDs of prompts that are relevant


class AnalyticsOverview(BaseModel):
    total_prompts: int
    total_signals: int
    top_prompt: Optional[str] = None
    categories: list[str]
