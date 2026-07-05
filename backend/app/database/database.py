"""Database configuration supporting Supabase PostgreSQL and local SQLite fallback."""
import os
from typing import Optional
from supabase import create_client, Client

from backend.app.core.config import settings
from backend.app.core.logger import logger

# ── Supabase REST API client ────────────────────────────────────────────────

_supabase_client: Optional[Client] = None


def get_supabase() -> Client:
    global _supabase_client
    if _supabase_client is None:
        url = settings.SUPABASE_URL
        key = settings.SUPABASE_KEY
        if url and key:
            _supabase_client = create_client(url, key)
            logger.info("Supabase REST client initialized.")
        else:
            logger.warning("Supabase credentials not configured.")
    return _supabase_client


def is_supabase_available() -> bool:
    """Returns True if DATABASE_URL points to Supabase PostgreSQL."""
    db_url = settings.DATABASE_URL or ""
    return "supabase.co" in db_url or "supabase" in db_url.lower()


# ── SQLAlchemy engine (uses DATABASE_URL from .env) ─────────────────────────

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in SQLALCHEMY_DATABASE_URL else {},
    echo=settings.DEBUG,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
