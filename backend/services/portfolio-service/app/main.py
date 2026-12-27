from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from app.api.admin_routes import router as admin_router
from app.api.routes import router
from app.core.admin_auth import SESSION_MAX_AGE, SESSION_SECRET
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import ContactMessage, Experience, Project, Skill
from app.services.seed import seed_portfolio


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_portfolio(db)
    yield


app = FastAPI(
    title="Nitesh Verma Portfolio API",
    description="Portfolio content and contact message API.",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    session_cookie="portfolio_admin",
    max_age=SESSION_MAX_AGE,
    same_site="strict",
    https_only=os.getenv("ADMIN_COOKIE_SECURE", "").lower() == "true",
)
app.include_router(router)
app.include_router(admin_router)
