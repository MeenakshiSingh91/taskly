from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name must not be blank or only spaces")
        return cleaned


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)

class ProjectSummary(BaseModel):
    """Task ke andar dikhane ke liye — chhota roop."""

    id: int
    name: str

class ProjectOut(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
model_config = ConfigDict(from_attributes=True)
