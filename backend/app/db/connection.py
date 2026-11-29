from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from fastapi import HTTPException

from app.core.config import settings

try:
    import psycopg  # noqa: F401
except ImportError:
    engine = None
    SessionLocal = None
else:
    engine = create_engine(settings.database_url, pool_pre_ping=True, pool_size=5, max_overflow=10)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    if SessionLocal is None:
        raise HTTPException(status_code=503, detail="PostgreSQL driver is missing; install backend/requirements.txt")
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def check_database() -> bool:
    if engine is None:
        return False
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True
