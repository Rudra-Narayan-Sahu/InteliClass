from typing import List, Optional, Dict, Any

from backend.app.repositories.student_repository import StudentRepository
from backend.app.schemas.student import StudentCreate, StudentUpdate, StudentOut
from backend.app.services.face_service import face_service
from backend.app.services.voice_service import voice_service
from backend.app.core.logger import logger


class StudentService:

    def __init__(self, db=None):
        self.repo = StudentRepository()

    def register(self, data: StudentCreate) -> StudentOut:
        existing = self.repo.get_by_roll_number(data.roll_number)
        if existing:
            raise ValueError(f"Student with roll number '{data.roll_number}' already exists.")
        student = self.repo.create(**data.model_dump())
        logger.info(f"Student registered: {student.get('name')} ({student.get('roll_number')})")
        return self._to_out(student)

    def get_by_id(self, student_id: int) -> Optional[StudentOut]:
        student = self.repo.get_by_id(student_id)
        if not student:
            return None
        return self._to_out(student)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[StudentOut]:
        students = self.repo.get_all(skip, limit)
        return [self._to_out(s) for s in students]

    def update(self, student_id: int, data: StudentUpdate) -> Optional[StudentOut]:
        student = self.repo.update(student_id, **data.model_dump(exclude_unset=True))
        if not student:
            return None
        return self._to_out(student)

    def delete(self, student_id: int) -> bool:
        return self.repo.delete(student_id)

    def register_face(self, student_id: int, image: bytes) -> Optional[StudentOut]:
        import cv2
        import numpy as np
        nparr = np.frombuffer(image, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        embedding_str = face_service.generate_embedding(img)
        if not embedding_str:
            raise ValueError("No face detected in the image. Please try again.")
        student = self.repo.update(student_id, face_embedding=embedding_str)
        if not student:
            raise ValueError("Student not found.")
        logger.info(f"Face embedding registered for student {student_id}")
        return self._to_out(student)

    def register_voice(self, student_id: int, audio: bytes) -> Optional[StudentOut]:
        embedding_str = voice_service.generate_embedding(audio)
        if not embedding_str:
            raise ValueError("Could not generate voice embedding. Please try again.")
        student = self.repo.update(student_id, voice_embedding=embedding_str)
        if not student:
            raise ValueError("Student not found.")
        logger.info(f"Voice embedding registered for student {student_id}")
        return self._to_out(student)

    @staticmethod
    def _to_out(student: dict) -> StudentOut:
        return StudentOut(
            id=student.get("id") or student.get("student_id"),
            name=student.get("name", ""),
            roll_number=student.get("roll_number", ""),
            department=student.get("department"),
            semester=student.get("semester"),
            email=student.get("email"),
            phone=student.get("phone"),
            has_face_embedding=bool(student.get("face_embedding")),
            has_voice_embedding=bool(student.get("voice_embedding")),
        )
