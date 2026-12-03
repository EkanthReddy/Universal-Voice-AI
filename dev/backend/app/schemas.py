from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

Language = Literal["te-IN", "hi-IN", "en-IN"]


class AgentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    language: Language = "te-IN"
    industry: str = Field(default="general", min_length=2, max_length=40)
    system_prompt: str = Field(
        default="You are a helpful voice assistant. Be concise and ask one question at a time.",
        min_length=10,
        max_length=8000,
    )


class AgentRead(BaseModel):
    id: UUID
    tenant_id: str
    name: str
    description: str | None
    language: Language
    industry: str
    system_prompt: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
