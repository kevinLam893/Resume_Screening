from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ChatSessionOut(BaseModel):
    id: int
    title: str
    created_at: Optional[datetime] = Field(default=None, alias="createdAt")
    updated_at: Optional[datetime] = Field(default=None, alias="updatedAt")

    model_config = {"from_attributes": True, "populate_by_name": True}


class ChatMessageOut(BaseModel):
    id: int
    role: str
    content: str
    matches: Optional[List[Any]] = None
    created_at: Optional[datetime] = Field(default=None, alias="createdAt")

    model_config = {"from_attributes": True, "populate_by_name": True}


class ChatSendRequest(BaseModel):
    content: str
