"""Student repository using SQLAlchemy (backed by Supabase PostgreSQL)."""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session

from backend.app.database.models import Student
from backend.app.database.database import SessionLocal


class StudentRepository:

    def _get_db(self):
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    def create(self, **kwargs) -> Student:
        db = SessionLocal()
        try:
            student = Student(**kwargs)
            db.add(student)
            db.commit()
            db.refresh(student)
            return self._to_dict(student)
        finally:
            db.close()

    def get_by_id(self, student_id: int) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            student = db.query(Student).filter(Student.id == student_id).first()
            return self._to_dict(student) if student else None
        finally:
            db.close()

    def get_by_roll_number(self, roll_number: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            student = db.query(Student).filter(Student.roll_number == roll_number).first()
            return self._to_dict(student) if student else None
        finally:
            db.close()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            students = db.query(Student).offset(skip).limit(limit).all()
            return [self._to_dict(s) for s in students]
        finally:
            db.close()

    def update(self, student_id: int, **kwargs) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            student = db.query(Student).filter(Student.id == student_id).first()
            if not student:
                return None
            for key, value in kwargs.items():
                if value is not None:
                    setattr(student, key, value)
            db.commit()
            db.refresh(student)
            return self._to_dict(student)
        finally:
            db.close()

    def delete(self, student_id: int) -> bool:
        db = SessionLocal()
        try:
            student = db.query(Student).filter(Student.id == student_id).first()
            if not student:
                return False
            db.delete(student)
            db.commit()
            return True
        finally:
            db.close()

    def count(self) -> int:
        db = SessionLocal()
        try:
            return db.query(Student).count()
        finally:
            db.close()

    @staticmethod
    def _to_dict(student: Student) -> dict:
        return {
            "id": student.id,
            "name": student.name,
            "roll_number": student.roll_number,
            "department": student.department,
            "semester": student.semester,
            "email": student.email,
            "phone": student.phone,
            "face_embedding": student.face_embedding,
            "voice_embedding": student.voice_embedding,
            "created_at": str(student.created_at) if student.created_at else None,
        }
