# ============================================================
# Pydantic models for Prompt, Signal, Chat
# ============================================================

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
import uuid


# ── Follow-up Q&A pair ──
class FollowUp(BaseModel):
    q: str = Field(..., min_length=1, max_length=500)
    a: str = Field(..., max_length=5000)


# ── Prompt document (stored in Cosmos DB) ──
class Prompt(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str = Field(..., min_length=1, max_length=100)
    question: str = Field(..., min_length=3, max_length=500)
    answer: str = Field("", max_length=5000)  # Seed answer (fallback if AI fails)
    clicks: int = 0                          # Total click signals
    daily_relevance: float = Field(1.0, ge=0.0, le=1.0)  # 0.0 – 1.0
    follow_ups: list[FollowUp] = Field(default=[], max_length=20)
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
    category: str = Field(..., min_length=1, max_length=100)
    question: str = Field(..., min_length=3, max_length=500)
    answer: str = Field("", max_length=5000)
    daily_relevance: float = Field(1.0, ge=0.0, le=1.0)
    follow_ups: list[FollowUp] = Field(default=[], max_length=20)


class PromptUpdate(BaseModel):
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    question: Optional[str] = Field(None, min_length=3, max_length=500)
    answer: Optional[str] = Field(None, max_length=5000)
    daily_relevance: Optional[float] = Field(None, ge=0.0, le=1.0)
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
    source: str = Field("click", pattern=r"^(click|expand|helpful|chat|search)$")


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    prompt_id: str = Field(..., min_length=1, max_length=100)


class ChatResponse(BaseModel):
    answer: str
    prompt_id: str


class ChatMessage(BaseModel):
    role: str = Field(..., pattern=r"^(user|assistant)$")
    content: str = Field(..., max_length=2000)


class ChatBotRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    history: list[ChatMessage] = Field(default=[], max_length=20)


class ChatBotResponse(BaseModel):
    reply: str
    related_prompts: list[str] = []   # IDs of prompts that are relevant


class AnalyticsOverview(BaseModel):
    total_prompts: int
    total_signals: int
    top_prompt: Optional[str] = None
    categories: list[str]
