"""Seed Supabase with initial users (reads creds from settings)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bcrypt
from supabase import create_client
from backend.app.core.config import settings


def hash_pw(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=4)).decode("utf-8")


def seed():
    sb = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)

    admin = sb.table("users").select("*").eq("username", "admin").execute()
    if not admin.data:
        sb.table("users").insert({
            "username": "admin",
            "password": hash_pw("admin123"),
            "name": "Administrator",
            "role": "admin",
        }).execute()
        print("Created admin / admin123")
    else:
        print("Admin already exists")

    faculty = sb.table("users").select("*").eq("username", "faculty").execute()
    if not faculty.data:
        sb.table("users").insert({
            "username": "faculty",
            "password": hash_pw("faculty123"),
            "name": "Faculty Member",
            "role": "faculty",
        }).execute()
        print("Created faculty / faculty123")
    else:
        print("Faculty already exists")

    student = sb.table("students").select("*").eq("roll_number", "CS001").execute()
    if not student.data:
        sb.table("students").insert({
            "name": "Test Student",
            "roll_number": "CS001",
            "department": "Computer Science",
            "semester": 3,
            "email": "student@test.com",
            "phone": "1234567890",
        }).execute()
        print("Created test student CS001")
    else:
        print("Test student already exists")

    print("Supabase seeded!")


if __name__ == "__main__":
    seed()
