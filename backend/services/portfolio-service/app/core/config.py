import os

from sqlalchemy.engine import URL


def build_database_url() -> str | URL:
    host = os.getenv("DB_HOST")
    if host:
        return URL.create(
            drivername="postgresql+psycopg",
            username=os.getenv("DB_USER", "portfolio"),
            password=os.getenv("DB_PASSWORD", ""),
            host=host,
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "portfolio"),
        )

    return os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://portfolio:portfolio_dev@localhost:5432/portfolio",
    )


DATABASE_URL = build_database_url()
