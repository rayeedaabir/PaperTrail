"""SQLite + SQLAlchemy setup.

The database only stores lightweight *metadata* about each paper (title, page
count, status). The heavy content — text chunks and their embeddings — lives in
the Chroma vector store. Keeping the two separate keeps this file tiny.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import get_settings

settings = get_settings()

# as_posix() gives a clean forward-slash path that SQLAlchemy accepts on Windows.
engine = create_engine(
    f"sqlite:///{settings.db_path.as_posix()}",
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency that yields a request-scoped database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create tables on startup if they do not exist yet."""
    from . import models  # noqa: F401  (imported for side effect: registers tables)

    Base.metadata.create_all(bind=engine)
