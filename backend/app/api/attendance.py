from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from backend.app.database.database import get_db
from backend.app.schemas.response import APIResponse
from backend.app.services.attendance_service import AttendanceService
from backend.app.dependencies import get_current_user

router = APIRouter(prefix="/api/attendance", tags=["Attendance"])


@router.post("/mark", response_model=APIResponse)
def mark_attendance(
    student_id: int = Form(...),
    face_image: Optional[UploadFile] = File(None),
    voice_audio: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    face_bytes = face_image.file.read() if face_image else None
    voice_bytes = voice_audio.file.read() if voice_audio else None

    if not face_bytes and not voice_bytes:
        raise HTTPException(status_code=400, detail="At least one biometric (face or voice) is required.")

    service = AttendanceService(db)
    try:
        record = service.mark_attendance(student_id, face_bytes, voice_bytes)
        return APIResponse(
            message="Attendance marked successfully.",
            data=record.model_dump(),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/today", response_model=APIResponse)
def get_today_attendance(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    service = AttendanceService(db)
    records = service.get_today_attendance()
    return APIResponse(data=[r.model_dump() for r in records])


@router.get("/report", response_model=APIResponse)
def get_attendance_report(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    service = AttendanceService(db)
    records = service.get_report(start_date, end_date)
    return APIResponse(data=[r.model_dump() for r in records])


@router.get("/student/{student_id}", response_model=APIResponse)
def get_student_attendance(student_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    service = AttendanceService(db)
    records = service.get_student_attendance(student_id)
    return APIResponse(data=[r.model_dump() for r in records])
