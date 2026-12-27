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


def create_project(db: Session, values: dict) -> Project:
    project = Project(**values)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_project(db: Session, project: Project, values: dict) -> Project:
    for key, value in values.items():
        setattr(project, key, value)
    db.commit()
    db.refresh(project)
    return project


def delete_record(db: Session, record: Project | Experience | Skill) -> None:
    db.delete(record)
    db.commit()


def create_experience(db: Session, values: dict) -> Experience:
    record = Experience(**values)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_experience(db: Session, record: Experience, values: dict) -> Experience:
    for key, value in values.items():
        setattr(record, key, value)
    db.commit()
    db.refresh(record)
    return record


def create_skill(db: Session, values: dict) -> Skill:
    record = Skill(**values)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_skill(db: Session, record: Skill, values: dict) -> Skill:
    for key, value in values.items():
        setattr(record, key, value)
    db.commit()
    db.refresh(record)
    return record
