import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Enum as SAEnum
from backend.app.database.database import Base
import enum


class AttendanceStatus(str, enum.Enum):
    PRESENT = "present"
    ABSENT = "absent"
    LATE = "late"


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    FACULTY = "faculty"
    STUDENT = "student"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    name = Column(String(200), nullable=False)
    role = Column(SAEnum(UserRole), default=UserRole.FACULTY, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    roll_number = Column(String(50), unique=True, nullable=False, index=True)
    department = Column(String(100), nullable=True)
    semester = Column(Integer, nullable=True)
    email = Column(String(200), nullable=True)
    phone = Column(String(20), nullable=True)
    face_embedding = Column(Text, nullable=True)
    voice_embedding = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, nullable=False, index=True)
    attendance_date = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))
    confidence_score = Column(Float, nullable=True)
    status = Column(SAEnum(AttendanceStatus), default=AttendanceStatus.PRESENT, nullable=False)
    verified_by_face = Column(Integer, default=0)
    verified_by_voice = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))


class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    event = Column(String(500), nullable=False)
    level = Column(String(20), default="info")
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))
