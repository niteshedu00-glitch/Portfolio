import os


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://portfolio:portfolio_dev@localhost:5432/portfolio",
)
