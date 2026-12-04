from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

Language = Literal["te-IN", "hi-IN", "en-IN"]


class SignupRequest(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=12, max_length=128)
    workspace_name: str = Field(min_length=2, max_length=120)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if value.count("@") != 1 or "." not in value.rsplit("@", 1)[-1]:
            raise ValueError("A valid email address is required")
        return value


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class UserRead(BaseModel):
    id: UUID
    email: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class WorkspaceRead(BaseModel):
    id: UUID
    name: str
    role: str
    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
    workspace: WorkspaceRead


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


class AgentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    language: Language | None = None
    industry: str | None = Field(default=None, min_length=2, max_length=40)
    system_prompt: str | None = Field(default=None, min_length=10, max_length=8000)


class WorkspaceUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=120)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Workspace name must contain at least 2 non-space characters")
        return value


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Workspace name must contain at least 2 non-space characters")
        return value
