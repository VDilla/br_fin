"""SQLAlchemy setup for Neon PostgreSQL and local SQLite tests."""
from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from ai.config import secret

Base = declarative_base()
engine = None
_SessionLocal = None

def _database_url():
    url = secret("DATABASE_URL")
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    if "neon.tech" in url and "sslmode=" not in url:
        url += ("&" if "?" in url else "?") + "sslmode=require"
    return url

@lru_cache(maxsize=1)
def get_engine():
    url = _database_url()
    if not url:
        return None
    options = {"pool_pre_ping": True}
    if url.startswith("sqlite"):
        options["connect_args"] = {"check_same_thread": False}
    else:
        options.update(pool_recycle=300, pool_size=3, max_overflow=2)
    return create_engine(url, **options)

def reset_engine():
    global engine, _SessionLocal
    if engine is not None:
        engine.dispose()
    engine = None
    _SessionLocal = None
    get_engine.cache_clear()

def ensure_schema():
    global engine, _SessionLocal
    engine = get_engine()
    if engine is None:
        return False
    from models import user, assignment, document, records
    Base.metadata.create_all(bind=engine)
    _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return True

def get_db():
    from fastapi import HTTPException
    if not ensure_schema():
        raise HTTPException(status_code=503, detail="DATABASE_URL is not set. Add it to the app's Secrets.")
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()
