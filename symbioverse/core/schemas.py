from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


class SymbiontInput(BaseModel):
    user_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    source: Literal["text", "voice"] = "text"
    mood_hint: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SymbiontMemorySnapshot(BaseModel):
    user_profile: str
    recent_context: list[str]
    emotion_history: list[str]


class SymbiontResponse(BaseModel):
    reply_text: str
    inferred_emotion: str
    world_building_suggestion: str
    reality_bleed_task: str
    safety_notes: list[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
