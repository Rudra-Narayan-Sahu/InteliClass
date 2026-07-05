"""Attendance repository using SQLAlchemy (backed by Supabase PostgreSQL)."""
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timezone

from backend.app.database.models import Attendance
from backend.app.database.database import SessionLocal


class AttendanceRepository:

    def create(self, **kwargs) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            record = Attendance(**kwargs)
            db.add(record)
            db.commit()
            db.refresh(record)
            return self._to_dict(record)
        finally:
            db.close()

    def get_by_id(self, attendance_id: int) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            record = db.query(Attendance).filter(Attendance.id == attendance_id).first()
            return self._to_dict(record) if record else None
        finally:
            db.close()

    def get_by_student_id(self, student_id: int, skip: int = 0, limit: int = 50) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            records = (
                db.query(Attendance)
                .filter(Attendance.student_id == student_id)
                .order_by(Attendance.attendance_date.desc())
                .offset(skip)
                .limit(limit)
                .all()
            )
            return [self._to_dict(r) for r in records]
        finally:
            db.close()

    def get_today_by_student(self, student_id: int) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            today_start = datetime.combine(date.today(), datetime.min.time())
            today_end = datetime.combine(date.today(), datetime.max.time())
            record = (
                db.query(Attendance)
                .filter(
                    Attendance.student_id == student_id,
                    Attendance.attendance_date >= today_start,
                    Attendance.attendance_date <= today_end,
                )
                .first()
            )
            return self._to_dict(record) if record else None
        finally:
            db.close()

    def get_today_all(self) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            today_start = datetime.combine(date.today(), datetime.min.time())
            today_end = datetime.combine(date.today(), datetime.max.time())
            records = (
                db.query(Attendance)
                .filter(
                    Attendance.attendance_date >= today_start,
                    Attendance.attendance_date <= today_end,
                )
                .order_by(Attendance.attendance_date.desc())
                .all()
            )
            return [self._to_dict(r) for r in records]
        finally:
            db.close()

    def get_report(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None,
                   skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            query = db.query(Attendance)
            if start_date:
                query = query.filter(Attendance.attendance_date >= start_date)
            if end_date:
                query = query.filter(Attendance.attendance_date <= end_date)
            records = query.order_by(Attendance.attendance_date.desc()).offset(skip).limit(limit).all()
            return [self._to_dict(r) for r in records]
        finally:
            db.close()

    def count_today(self) -> int:
        db = SessionLocal()
        try:
            today_start = datetime.combine(date.today(), datetime.min.time())
            today_end = datetime.combine(date.today(), datetime.max.time())
            from sqlalchemy import func
            return (
                db.query(func.count(Attendance.id))
                .filter(
                    Attendance.attendance_date >= today_start,
                    Attendance.attendance_date <= today_end,
                )
                .scalar()
                or 0
            )
        finally:
            db.close()

    @staticmethod
    def _to_dict(record: Attendance) -> dict:
        return {
            "id": record.id,
            "student_id": record.student_id,
            "attendance_date": str(record.attendance_date) if record.attendance_date else None,
            "confidence_score": record.confidence_score,
            "status": record.status.value if hasattr(record.status, "value") else record.status,
            "verified_by_face": record.verified_by_face or 0,
            "verified_by_voice": record.verified_by_voice or 0,
            "created_at": str(record.created_at) if record.created_at else None,
        }
