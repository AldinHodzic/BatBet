import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Engine: manages the pool of connections to PostgreSQL. One per application.
# DATABASE_URL is set in compose.yaml; without it the app stops right here.
engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)

# Session factory: every call to SessionLocal() makes a new session.
# Nothing is saved until the code calls db.commit().
SessionLocal = sessionmaker(bind=engine, autoflush=False)


# Base class: every model inherits from it, so Base.metadata knows all tables.
class Base(DeclarativeBase):
    pass


# FastAPI dependency: gives one session per request and always closes it,
# even if the route raises an error. Uncommitted changes are rolled back.
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
