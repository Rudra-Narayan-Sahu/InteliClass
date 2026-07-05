from pydantic import BaseModel, Field
from typing import Optional


class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    roll_number: str = Field(..., min_length=1, max_length=50)
    department: Optional[str] = None
    semester: Optional[int] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    semester: Optional[int] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    face_embedding: Optional[str] = None
    voice_embedding: Optional[str] = None


class StudentOut(BaseModel):
    id: int
    name: str
    roll_number: str
    department: Optional[str] = None
    semester: Optional[int] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    has_face_embedding: bool = False
    has_voice_embedding: bool = False

    class Config:
        from_attributes = True


class StudentRegisterFace(BaseModel):
    student_id: int


class StudentRegisterVoice(BaseModel):
    student_id: int
