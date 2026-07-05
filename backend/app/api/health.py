from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from backend.app.database.database import get_db, engine
from backend.app.schemas.response import APIResponse
from backend.app.core.logger import logger

router = APIRouter(tags=["Health"])


@router.get("/", response_model=APIResponse)
@router.get("/health", response_model=APIResponse)
def health_check(db: Session = Depends(get_db)):
    db_status = "unhealthy"
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Health check: database error - {e}")

    return APIResponse(
        message="AI Attendance System is running.",
        data={
            "status": "running",
            "database": db_status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )
