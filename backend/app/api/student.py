from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List

from backend.app.database.database import get_db
from backend.app.schemas.student import StudentCreate, StudentUpdate, StudentOut
from backend.app.schemas.response import APIResponse
from backend.app.services.student_service import StudentService
from backend.app.dependencies import get_current_user

router = APIRouter(prefix="/api/student", tags=["Student"])


@router.post("/register", response_model=APIResponse)
def register_student(data: StudentCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    service = StudentService(db)
    try:
        student = service.register(data)
        return APIResponse(message="Student registered successfully.", data=student.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/all", response_model=APIResponse)
def get_all_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    service = StudentService(db)
    students = service.get_all(skip, limit)
    return APIResponse(data=[s.model_dump() for s in students])


@router.get("/{student_id}", response_model=APIResponse)
def get_student(student_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    service = StudentService(db)
    student = service.get_by_id(student_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found.")
    return APIResponse(data=student.model_dump())


@router.put("/{student_id}", response_model=APIResponse)
def update_student(student_id: int, data: StudentUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    service = StudentService(db)
    try:
        student = service.update(student_id, data)
        if not student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found.")
        return APIResponse(message="Student updated successfully.", data=student.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{student_id}", response_model=APIResponse)
def delete_student(student_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    service = StudentService(db)
    if not service.delete(student_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found.")
    return APIResponse(message="Student deleted successfully.")


@router.post("/register-face/{student_id}", response_model=APIResponse)
def register_face(
    student_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    service = StudentService(db)
    image_bytes = file.file.read()
    try:
        student = service.register_face(student_id, image_bytes)
        return APIResponse(message="Face registered successfully.", data=student.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/register-voice/{student_id}", response_model=APIResponse)
def register_voice(
    student_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    service = StudentService(db)
    audio_bytes = file.file.read()
    try:
        student = service.register_voice(student_id, audio_bytes)
        return APIResponse(message="Voice registered successfully.", data=student.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
