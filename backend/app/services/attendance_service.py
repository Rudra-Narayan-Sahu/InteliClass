from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from backend.app.repositories.attendance_repository import AttendanceRepository
from backend.app.repositories.student_repository import StudentRepository
from backend.app.schemas.attendance import AttendanceOut
from backend.app.services.face_service import face_service
from backend.app.services.voice_service import voice_service
from backend.app.ai_models.fusion_model import fusion_model
from backend.app.database.models import AttendanceStatus
from backend.app.core.logger import logger


class AttendanceService:

    def __init__(self, db: Session):
        self.att_repo = AttendanceRepository(db)
        self.stu_repo = StudentRepository(db)

    def mark_attendance(
        self,
        student_id: int,
        face_image: Optional[bytes] = None,
        voice_audio: Optional[bytes] = None,
    ) -> AttendanceOut:
        student = self.stu_repo.get_by_id(student_id)
        if not student:
            raise ValueError("Student not found.")

        existing_today = self.att_repo.get_today_by_student(student_id)
        if existing_today:
            raise ValueError(f"Attendance already marked today for {student.name}.")

        face_match = False
        voice_match = False
        face_confidence = None
        voice_confidence = None

        if face_image and student.face_embedding:
            import cv2
            import numpy as np
            nparr = np.frombuffer(face_image, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            face_match, face_confidence = face_service.verify(img, student.face_embedding)

        if voice_audio and student.voice_embedding:
            voice_match, voice_confidence = voice_service.verify(voice_audio, student.voice_embedding)

        is_match, fused_confidence = fusion_model.predict(face_confidence, voice_confidence)

        if not is_match:
            logger.warning(f"Attendance rejected for student {student_id}: face={face_match}, voice={voice_match}")
            raise ValueError("Biometric verification failed. Please try again.")

        record = self.att_repo.create(
            student_id=student_id,
            confidence_score=fused_confidence,
            status=AttendanceStatus.PRESENT,
            verified_by_face=int(face_match),
            verified_by_voice=int(voice_match),
        )

        logger.info(f"Attendance marked for {student.name} (confidence: {fused_confidence:.2f})")
        return self._to_out(record, student)

    def get_today_attendance(self) -> List[AttendanceOut]:
        records = self.att_repo.get_today_all()
        return [self._enrich(r) for r in records]

    def get_student_attendance(self, student_id: int) -> List[AttendanceOut]:
        records = self.att_repo.get_by_student_id(student_id)
        return [self._enrich(r) for r in records]

    def get_report(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> List[AttendanceOut]:
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        records = self.att_repo.get_report(start, end)
        return [self._enrich(r) for r in records]

    def _enrich(self, record) -> AttendanceOut:
        student = self.stu_repo.get_by_id(record.student_id)
        return self._to_out(record, student)

    @staticmethod
    def _to_out(record, student=None) -> AttendanceOut:
        return AttendanceOut(
            id=record.id,
            student_id=record.student_id,
            student_name=student.name if student else None,
            roll_number=student.roll_number if student else None,
            attendance_date=record.attendance_date,
            confidence_score=record.confidence_score,
            status=record.status.value if hasattr(record.status, 'value') else record.status,
            verified_by_face=record.verified_by_face or 0,
            verified_by_voice=record.verified_by_voice or 0,
        )
