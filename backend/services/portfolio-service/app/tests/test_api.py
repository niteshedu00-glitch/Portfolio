import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.routes import router
from app.db.base import Base
from app.db.session import get_db
from app.services.seed import seed_portfolio


@pytest.fixture
def client():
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
