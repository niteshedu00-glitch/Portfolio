from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ContactMessage, Experience, Project, Skill
from app.schemas.portfolio import ContactCreate


def list_projects(db: Session) -> list[Project]:
    return list(db.scalars(select(Project).order_by(Project.sort_order, Project.id)))


def list_experience(db: Session) -> list[Experience]:
    return list(db.scalars(select(Experience).order_by(Experience.sort_order, Experience.id)))


def list_skills(db: Session) -> list[Skill]:
    return list(db.scalars(select(Skill).order_by(Skill.sort_order, Skill.id)))


def create_contact(db: Session, payload: ContactCreate) -> ContactMessage:
    contact = ContactMessage(
        name=payload.name.strip(),
        email=str(payload.email),
        message=payload.message.strip(),
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact
