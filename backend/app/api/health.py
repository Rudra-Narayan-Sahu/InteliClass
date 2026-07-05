from fastapi import APIRouter
from datetime import datetime, timezone

from backend.app.schemas.response import APIResponse
from backend.app.database.database import is_supabase_available, SessionLocal
from backend.app.core.logger import logger

router = APIRouter(tags=["Health"])


@router.get("/", response_model=APIResponse)
@router.get("/health", response_model=APIResponse)
def health_check():
    db_status = "unknown"
    if is_supabase_available():
        db_status = "healthy (Supabase)"
    else:
        try:
            from sqlalchemy import text
            db = SessionLocal()
            db.execute(text("SELECT 1"))
            db.close()
            db_status = "healthy (SQLite)"
        except Exception as e:
            db_status = f"unhealthy: {str(e)[:50]}"
            logger.error(f"Health check: database error - {e}")

    return APIResponse(
        message="AI Attendance System is running.",
        data={
            "status": "running",
            "database": db_status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )
