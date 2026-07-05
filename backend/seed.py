"""Seed the database with initial admin user and sample data."""
from backend.app.database.database import SessionLocal, engine, Base
from backend.app.database.models import User, Student, UserRole
from backend.app.core.security import hash_password


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if not db.query(User).filter(User.username == "admin").first():
        admin = User(
            username="admin",
            password=hash_password("admin123"),
            name="Administrator",
            role=UserRole.ADMIN,
        )
        db.add(admin)
        print("Created admin user: admin / admin123")

    if not db.query(User).filter(User.username == "faculty").first():
        faculty = User(
            username="faculty",
            password=hash_password("faculty123"),
            name="Faculty Member",
            role=UserRole.FACULTY,
        )
        db.add(faculty)
        print("Created faculty user: faculty / faculty123")

    if not db.query(Student).filter(Student.roll_number == "CS001").first():
        student = Student(
            name="Test Student",
            roll_number="CS001",
            department="Computer Science",
            semester=3,
            email="student@test.com",
            phone="1234567890",
        )
        db.add(student)
        print("Created test student: CS001")

    db.commit()
    db.close()
    print("Database seeded successfully.")


if __name__ == "__main__":
    seed()
