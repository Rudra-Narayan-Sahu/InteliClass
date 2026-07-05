from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AttendanceMark(BaseModel):
    student_id: int
    face_image: Optional[str] = None
    voice_audio: Optional[str] = None


class AttendanceOut(BaseModel):
    id: int
    student_id: int
    student_name: Optional[str] = None
    roll_number: Optional[str] = None
    attendance_date: datetime
    confidence_score: Optional[float] = None
    status: str
    verified_by_face: int
    verified_by_voice: int

    class Config:
        from_attributes = True


class AttendanceReportParams(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    department: Optional[str] = None
    semester: Optional[int] = None
