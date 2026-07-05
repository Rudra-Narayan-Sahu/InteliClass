from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.database.models import Student


class StudentRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> Student:
        student = Student(**kwargs)
        self.db.add(student)
        self.db.commit()
        self.db.refresh(student)
        return student

    def get_by_id(self, student_id: int) -> Optional[Student]:
        return self.db.query(Student).filter(Student.id == student_id).first()

    def get_by_roll_number(self, roll_number: str) -> Optional[Student]:
        return self.db.query(Student).filter(Student.roll_number == roll_number).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Student]:
        return self.db.query(Student).offset(skip).limit(limit).all()

    def update(self, student_id: int, **kwargs) -> Optional[Student]:
        student = self.get_by_id(student_id)
        if not student:
            return None
        for key, value in kwargs.items():
            if value is not None:
                setattr(student, key, value)
        self.db.commit()
        self.db.refresh(student)
        return student

    def delete(self, student_id: int) -> bool:
        student = self.get_by_id(student_id)
        if not student:
            return False
        self.db.delete(student)
        self.db.commit()
        return True

    def count(self) -> int:
        return self.db.query(Student).count()
