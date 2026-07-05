from typing import List, Optional
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.app.database.models import Attendance, AttendanceStatus


class AttendanceRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> Attendance:
        record = Attendance(**kwargs)
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def get_by_id(self, attendance_id: int) -> Optional[Attendance]:
        return self.db.query(Attendance).filter(Attendance.id == attendance_id).first()

    def get_by_student_id(self, student_id: int, skip: int = 0, limit: int = 50) -> List[Attendance]:
        return (
            self.db.query(Attendance)
            .filter(Attendance.student_id == student_id)
            .order_by(Attendance.attendance_date.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_today_by_student(self, student_id: int) -> Optional[Attendance]:
        today_start = datetime.combine(date.today(), datetime.min.time())
        today_end = datetime.combine(date.today(), datetime.max.time())
        return (
            self.db.query(Attendance)
            .filter(
                Attendance.student_id == student_id,
                Attendance.attendance_date >= today_start,
                Attendance.attendance_date <= today_end,
            )
            .first()
        )

    def get_today_all(self) -> List[Attendance]:
        today_start = datetime.combine(date.today(), datetime.min.time())
        today_end = datetime.combine(date.today(), datetime.max.time())
        return (
            self.db.query(Attendance)
            .filter(
                Attendance.attendance_date >= today_start,
                Attendance.attendance_date <= today_end,
            )
            .order_by(Attendance.attendance_date.desc())
            .all()
        )

    def get_report(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Attendance]:
        query = self.db.query(Attendance)
        if start_date:
            query = query.filter(Attendance.attendance_date >= start_date)
        if end_date:
            query = query.filter(Attendance.attendance_date <= end_date)
        return query.order_by(Attendance.attendance_date.desc()).offset(skip).limit(limit).all()

    def count_today(self) -> int:
        today_start = datetime.combine(date.today(), datetime.min.time())
        today_end = datetime.combine(date.today(), datetime.max.time())
        return (
            self.db.query(func.count(Attendance.id))
            .filter(
                Attendance.attendance_date >= today_start,
                Attendance.attendance_date <= today_end,
            )
            .scalar()
            or 0
        )
