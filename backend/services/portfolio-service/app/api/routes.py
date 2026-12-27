from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories import portfolio
from app.schemas.portfolio import (
    ContactCreate,
    ContactCreated,
    ExperienceRead,
    ProjectRead,
    SkillRead,
)


router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/projects", response_model=list[ProjectRead])
def get_projects(db: Session = Depends(get_db)) -> list[ProjectRead]:
    records = portfolio.list_projects(db)
    return [
        ProjectRead(
            id=record.id,
            name=record.name,
            summary=record.summary,
            technologies=[item.strip() for item in record.technologies.split(",")],
            demo_url=record.demo_url,
            source_url=record.source_url,
        )
        for record in records
    ]


@router.get("/experience", response_model=list[ExperienceRead])
def get_experience(db: Session = Depends(get_db)) -> list[ExperienceRead]:
    return portfolio.list_experience(db)


@router.get("/skills", response_model=list[SkillRead])
def get_skills(db: Session = Depends(get_db)) -> list[SkillRead]:
    return portfolio.list_skills(db)


@router.post(
    "/contact",
    response_model=ContactCreated,
    status_code=status.HTTP_201_CREATED,
)
def post_contact(
    payload: ContactCreate,
    db: Session = Depends(get_db),
) -> ContactCreated:
    return portfolio.create_contact(db, payload)
