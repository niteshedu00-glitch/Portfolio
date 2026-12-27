from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    summary: str
    technologies: list[str]
    demo_url: str | None
    source_url: str | None


class ExperienceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization: str
    role: str
    period: str
    details: str


class SkillRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str


class ContactCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    message: str = Field(min_length=10, max_length=5000)


class ContactCreated(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
