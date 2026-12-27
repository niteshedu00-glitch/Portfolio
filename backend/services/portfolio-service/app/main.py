from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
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
app.include_router(router)
