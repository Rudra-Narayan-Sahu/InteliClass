"""Seed the database with initial admin user and sample data."""
from backend.app.core.security import hash_password
from backend.app.database.database import is_supabase_available, get_supabase, SessionLocal, engine, Base
from backend.app.core.logger import logger


def seed():
    if is_supabase_available():
        sb = get_supabase()

        admin = sb.table("users").select("*").eq("username", "admin").execute()
        if not admin.data:
            sb.table("users").insert({
                "username": "admin",
                "password": hash_password("admin123"),
                "name": "Administrator",
                "role": "admin",
            }).execute()
            print("Created admin user: admin / admin123")

        faculty = sb.table("users").select("*").eq("username", "faculty").execute()
        if not faculty.data:
            sb.table("users").insert({
                "username": "faculty",
                "password": hash_password("faculty123"),
                "name": "Faculty Member",
                "role": "faculty",
            }).execute()
            print("Created faculty user: faculty / faculty123")

        demo = sb.table("students").select("*").eq("roll_number", "CS001").execute()
        if not demo.data:
            sb.table("students").insert({
                "name": "Test Student",
                "roll_number": "CS001",
                "department": "Computer Science",
                "semester": 3,
                "email": "student@test.com",
                "phone": "1234567890",
            }).execute()
            print("Created test student: CS001")
    else:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()

        from backend.app.database.models import User, Student

        if not db.query(User).filter(User.username == "admin").first():
            db.add(User(username="admin", password=hash_password("admin123"), name="Administrator", role="admin"))
            print("Created admin user: admin / admin123")

        if not db.query(User).filter(User.username == "faculty").first():
            db.add(User(username="faculty", password=hash_password("faculty123"), name="Faculty Member", role="faculty"))
            print("Created faculty user: faculty / faculty123")

        if not db.query(Student).filter(Student.roll_number == "CS001").first():
            db.add(Student(name="Test Student", roll_number="CS001", department="Computer Science", semester=3, email="student@test.com", phone="1234567890"))
            print("Created test student: CS001")

        db.commit()
        db.close()

    print("Database seeded successfully.")


if __name__ == "__main__":
    seed()
