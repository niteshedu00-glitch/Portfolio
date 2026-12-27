import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from starlette.middleware.sessions import SessionMiddleware

from app.api.admin_routes import router as admin_router
from app.api.routes import router
from app.core.admin_auth import SESSION_MAX_AGE, SESSION_SECRET
from app.db.base import Base
from app.db.session import get_db
from app.services.seed import seed_portfolio


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_USERNAME", "portfolio-owner")
    monkeypatch.setenv("ADMIN_PASSWORD", "a-strong-test-password")
    monkeypatch.setenv("ADMIN_SESSION_SECRET", "test-secret-that-is-at-least-32-chars-long")
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_sessions = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with test_sessions() as session:
            yield session

    app = FastAPI()
    app.include_router(router)
    app.include_router(admin_router)
    app.add_middleware(
        SessionMiddleware,
        secret_key=SESSION_SECRET,
        session_cookie="portfolio_admin",
        max_age=SESSION_MAX_AGE,
        same_site="strict",
    )
    app.dependency_overrides[get_db] = override_get_db

    with test_sessions() as session:
        seed_portfolio(session)

    with TestClient(app) as test_client:
        yield test_client

    engine.dispose()


def test_portfolio_endpoints_return_seeded_records(client):
    projects = client.get("/api/projects")
    experience = client.get("/api/experience")
    skills = client.get("/api/skills")

    assert projects.status_code == 200
    assert len(projects.json()) == 4
    assert projects.json()[0]["technologies"][0] == "Python"
    assert experience.status_code == 200
    assert len(experience.json()) == 4
    assert skills.status_code == 200
    assert "FastAPI" in [skill["name"] for skill in skills.json()]


def test_contact_endpoint_persists_valid_message_and_rejects_bad_email(client):
    response = client.post(
        "/api/contact",
        json={
            "name": "A visitor",
            "email": "visitor@example.com",
            "message": "I would like to discuss a project.",
        },
    )

    assert response.status_code == 201
    assert response.json()["id"] > 0
    assert response.json()["created_at"]
    invalid = client.post(
        "/api/contact",
        json={
            "name": "A visitor",
            "email": "invalid",
            "message": "I would like to discuss a project.",
        },
    )
    assert invalid.status_code == 422


def test_admin_content_requires_login_and_can_update_public_project(client):
    assert client.get("/api/admin/projects").status_code == 401

    login = client.post(
        "/api/admin/login",
        headers={"Origin": "http://testserver"},
        json={"username": "portfolio-owner", "password": "a-strong-test-password"},
    )
    assert login.status_code == 200
    assert "httponly" in login.headers["set-cookie"].lower()

    projects = client.get("/api/admin/projects")
    assert projects.status_code == 200
    project = projects.json()[0]
    assert project["sort_order"] == 1
    project["summary"] = "Updated by the private editor."
    updated = client.put(
        f"/api/admin/projects/{project['id']}",
        headers={"Origin": "http://testserver"},
        json=project,
    )
    assert updated.status_code == 200
    assert updated.json()["sort_order"] == project["sort_order"]
    assert client.get("/api/projects").json()[0]["summary"] == "Updated by the private editor."

    skill = client.get("/api/admin/skills").json()[0]
    assert skill["sort_order"] == 1
    skill_update = client.put(
        f"/api/admin/skills/{skill['id']}",
        headers={"Origin": "http://testserver"},
        json=skill,
    )
    assert skill_update.status_code == 200
    assert skill_update.json()["sort_order"] == 1

    logout = client.post(
        "/api/admin/logout",
        headers={"Origin": "http://testserver"},
        json={},
    )
    assert logout.status_code == 200
    assert client.get("/api/admin/projects").status_code == 401


def test_admin_rejects_wrong_credentials_and_cross_origin_login(client):
    wrong_password = client.post(
        "/api/admin/login",
        headers={"Origin": "http://testserver"},
        json={"username": "portfolio-owner", "password": "incorrect-password"},
    )
    assert wrong_password.status_code == 401

    cross_origin = client.post(
        "/api/admin/login",
        headers={"Origin": "https://attacker.example"},
        json={"username": "portfolio-owner", "password": "a-strong-test-password"},
    )
    assert cross_origin.status_code == 403


def test_admin_fails_closed_when_credentials_are_not_configured(client, monkeypatch):
    monkeypatch.setenv("ADMIN_USERNAME", "")
    monkeypatch.setenv("ADMIN_PASSWORD", "")
    monkeypatch.setenv("ADMIN_SESSION_SECRET", "")

    assert client.get("/api/admin/session").json() == {
        "configured": False,
        "authenticated": False,
    }
    response = client.post(
        "/api/admin/login",
        headers={"Origin": "http://testserver"},
        json={"username": "owner", "password": "a-strong-test-password"},
    )
    assert response.status_code == 503
