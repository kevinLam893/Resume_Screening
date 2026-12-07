from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ChatSessionOut(BaseModel):
    id: int
    title: str
    created_at: Optional[datetime] = Field(default=None, alias="createdAt")
    updated_at: Optional[datetime] = Field(default=None, alias="updatedAt")

    model_config = {"from_attributes": True, "populate_by_name": True}


class ChatCriteriaOut(BaseModel):
    years_min: Optional[float] = Field(default=None, alias="yearsMin")
    skills: List[str] = Field(default_factory=list)
    education: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)
    semantic_query: Optional[str] = Field(default=None, alias="semanticQuery")

    model_config = {"populate_by_name": True}


class ChatFollowUpOut(BaseModel):
    label: str
    text: str


class ChatMatchOut(BaseModel):
    id: Optional[int] = None
    resume_id: int = Field(alias="resumeId")
    name: Optional[str] = None
    years_experience: Optional[float] = Field(default=None, alias="yearsExperience")
    skills: List[Any] = Field(default_factory=list)
    summary: Optional[str] = None
    score: float
    rank: Optional[int] = None
    reason: Optional[str] = None
    hits: List[str] = Field(default_factory=list)
    misses: List[str] = Field(default_factory=list)
    highlights: List[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class ChatMessageOut(BaseModel):
    id: int
    role: str
    content: str
    matches: Optional[List[Any]] = None
    criteria: Optional[Any] = None
    follow_ups: Optional[List[Any]] = Field(default=None, alias="followUps")
    created_at: Optional[datetime] = Field(default=None, alias="createdAt")

    model_config = {"from_attributes": True, "populate_by_name": True}


class ChatSendRequest(BaseModel):
    content: str
