"""
SQLAlchemy Database Engine & Session Factory.

What: Configures the SQLite/PostgreSQL engine, sets SQLite safety pragmas
      (WAL mode + foreign keys), and exposes the `get_db` FastAPI dependency.
Why: Enables zero-config local SQLite persistence with safe concurrent reads/writes
     and cascade-safe foreign keys while keeping PostgreSQL drop-in compatible.
Used by: All SQLAlchemy models (`Base`), `init_db.py`, and every API route (`Depends(get_db)`).
"""

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.core.config import settings

# SQLite connection args for multi-threaded FastAPI request handling
is_sqlite = settings.DATABASE_URL.startswith("sqlite")
connect_args = {"check_same_thread": False} if is_sqlite else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)


@event.listens_for(Engine, "connect")
def _set_sqlite_pragmas(dbapi_connection, connection_record):
    """Enables foreign-key cascade enforcement and WAL concurrency on every SQLite connection."""
    if is_sqlite:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a scoped SQLAlchemy session and closes it after the request."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
