from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.admin_auth import (
    SESSION_MAX_AGE,
    admin_credentials,
    check_login_rate_limit,
    require_admin,
    require_same_origin,
    verify_credentials,
)
from app.db.session import get_db
from app.models import Experience, Project, Skill
from app.repositories import portfolio
from app.schemas.portfolio import (
    AdminExperienceRead,
    AdminLogin,
    AdminProjectRead,
    AdminSkillRead,
    ExperienceWrite,
    ProjectRead,
    ProjectWrite,
    SkillWrite,
)


router = APIRouter(prefix="/api/admin")


def project_read(record: Project) -> AdminProjectRead:
    return AdminProjectRead(
        id=record.id,
        name=record.name,
        summary=record.summary,
        technologies=[item.strip() for item in record.technologies.split(",")],
        demo_url=record.demo_url,
        source_url=record.source_url,
        sort_order=record.sort_order,
    )


@router.get("/session")
def get_admin_session(request: Request) -> dict[str, bool]:
    credentials = admin_credentials()
    configured = credentials is not None
    username = request.session.get("admin")
    authenticated = (
        configured
        and isinstance(username, str)
        and username == credentials[0]
    )
    return {"configured": configured, "authenticated": authenticated}


@router.post("/login")
def login(
    payload: AdminLogin,
    request: Request,
) -> dict[str, bool]:
    require_same_origin(request)
    if admin_credentials() is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin login is not configured on the server.",
        )
    client_key = request.client.host if request.client else "unknown"
    check_login_rate_limit(client_key)
    if not verify_credentials(payload.username, payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    request.session.clear()
    request.session["admin"] = payload.username
    return {"authenticated": True}


@router.post("/logout")
def logout(request: Request) -> dict[str, bool]:
    require_same_origin(request)
    request.session.clear()
    return {"authenticated": False}


@router.get("/projects", response_model=list[AdminProjectRead])
def admin_list_projects(
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[AdminProjectRead]:
    return [project_read(record) for record in portfolio.list_projects(db)]


@router.post("/projects", response_model=AdminProjectRead, status_code=status.HTTP_201_CREATED)
def admin_create_project(
    payload: ProjectWrite,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminProjectRead:
    require_same_origin(request)
    values = payload.model_dump(exclude={"technologies"})
    values["technologies"] = ", ".join(payload.technologies)
    return project_read(portfolio.create_project(db, values))


@router.put("/projects/{record_id}", response_model=AdminProjectRead)
def admin_update_project(
    record_id: int,
    payload: ProjectWrite,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminProjectRead:
    require_same_origin(request)
    record = db.get(Project, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    values = payload.model_dump(exclude={"technologies"})
    values["technologies"] = ", ".join(payload.technologies)
    return project_read(portfolio.update_project(db, record, values))


@router.delete("/projects/{record_id}")
def admin_delete_project(
    record_id: int,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    require_same_origin(request)
    record = db.get(Project, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    portfolio.delete_record(db, record)
    return {"deleted": True}


@router.get("/experience", response_model=list[AdminExperienceRead])
def admin_list_experience(
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[AdminExperienceRead]:
    return portfolio.list_experience(db)


@router.post("/experience", response_model=AdminExperienceRead, status_code=status.HTTP_201_CREATED)
def admin_create_experience(
    payload: ExperienceWrite,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminExperienceRead:
    require_same_origin(request)
    return portfolio.create_experience(db, payload.model_dump())


@router.put("/experience/{record_id}", response_model=AdminExperienceRead)
def admin_update_experience(
    record_id: int,
    payload: ExperienceWrite,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminExperienceRead:
    require_same_origin(request)
    record = db.get(Experience, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experience not found")
    return portfolio.update_experience(db, record, payload.model_dump())


@router.delete("/experience/{record_id}")
def admin_delete_experience(
    record_id: int,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    require_same_origin(request)
    record = db.get(Experience, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experience not found")
    portfolio.delete_record(db, record)
    return {"deleted": True}


@router.get("/skills", response_model=list[AdminSkillRead])
def admin_list_skills(
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[AdminSkillRead]:
    return portfolio.list_skills(db)


@router.post("/skills", response_model=AdminSkillRead, status_code=status.HTTP_201_CREATED)
def admin_create_skill(
    payload: SkillWrite,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminSkillRead:
    require_same_origin(request)
    try:
        return portfolio.create_skill(db, payload.model_dump())
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That skill already exists") from error


@router.put("/skills/{record_id}", response_model=AdminSkillRead)
def admin_update_skill(
    record_id: int,
    payload: SkillWrite,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminSkillRead:
    require_same_origin(request)
    record = db.get(Skill, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")
    try:
        return portfolio.update_skill(db, record, payload.model_dump())
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That skill already exists") from error


@router.delete("/skills/{record_id}")
def admin_delete_skill(
    record_id: int,
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    require_same_origin(request)
    record = db.get(Skill, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")
    portfolio.delete_record(db, record)
    return {"deleted": True}
