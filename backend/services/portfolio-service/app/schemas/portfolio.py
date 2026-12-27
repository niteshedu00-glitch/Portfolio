from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, EmailStr, Field, field_validator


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


class AdminProjectRead(ProjectRead):
    sort_order: int


class AdminExperienceRead(ExperienceRead):
    sort_order: int


class AdminSkillRead(SkillRead):
    sort_order: int


class ContactCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    message: str = Field(min_length=10, max_length=5000)


class ContactCreated(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class ProjectWrite(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    summary: str = Field(min_length=1, max_length=5000)
    technologies: list[str] = Field(min_length=1, max_length=30)
    demo_url: str | None = Field(default=None, max_length=500)
    source_url: str | None = Field(default=None, max_length=500)
    sort_order: int = Field(default=0, ge=0, le=10000)

    @field_validator("name", "summary")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value

    @field_validator("technologies")
    @classmethod
    def clean_technologies(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values]
        if any(not value or len(value) > 60 for value in cleaned):
            raise ValueError("Each technology must contain 1 to 60 characters")
        if len(", ".join(cleaned)) > 300:
            raise ValueError("Combined technologies must not exceed 300 characters")
        return cleaned

    @field_validator("demo_url", "source_url")
    @classmethod
    def validate_project_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return str(AnyHttpUrl(value.strip()))


class ExperienceWrite(BaseModel):
    organization: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=120)
    period: str = Field(min_length=1, max_length=80)
    details: str = Field(min_length=1, max_length=5000)
    sort_order: int = Field(default=0, ge=0, le=10000)

    @field_validator("organization", "role", "period", "details")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class SkillWrite(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    category: str = Field(min_length=1, max_length=60)
    sort_order: int = Field(default=0, ge=0, le=10000)

    @field_validator("name", "category")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class AdminLogin(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)
