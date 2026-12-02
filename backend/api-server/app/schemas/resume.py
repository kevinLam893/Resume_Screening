from datetime import datetime
from decimal import Decimal
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ResumeOut(BaseModel):
    id: int
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    years_experience: Optional[Decimal] = Field(default=None, alias="yearsExperience")
    skills: Optional[List[Any]] = None
    education: Optional[str] = None
    summary: Optional[str] = None
    raw_text: Optional[str] = Field(default=None, alias="rawText")
    source: str
    source_url: Optional[str] = Field(default=None, alias="sourceUrl")
    original_filename: Optional[str] = Field(default=None, alias="originalFilename")
    status: str
    tags: Optional[List[Any]] = None
    notes: Optional[str] = None
    parse_error: Optional[str] = Field(default=None, alias="parseError")
    created_at: Optional[datetime] = Field(default=None, alias="createdAt")
    updated_at: Optional[datetime] = Field(default=None, alias="updatedAt")

    model_config = {"from_attributes": True, "populate_by_name": True}


class ResumeUpdate(BaseModel):
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    status: Optional[str] = None
    name: Optional[str] = None


class UrlIngestRequest(BaseModel):
    url: str
    source_type: str = Field(default="generic", alias="sourceType")

    model_config = {"populate_by_name": True}


class IngestJobOut(BaseModel):
    id: int
    source: str
    status: str
    resume_id: Optional[int] = Field(default=None, alias="resumeId")
    payload: Optional[dict[str, Any]] = None
    error_message: Optional[str] = Field(default=None, alias="errorMessage")
    logs: Optional[str] = None
    created_at: Optional[datetime] = Field(default=None, alias="createdAt")

    model_config = {"from_attributes": True, "populate_by_name": True}
