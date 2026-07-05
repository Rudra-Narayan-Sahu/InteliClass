"""Seed Supabase via REST API (reads creds from settings)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import urllib.request
import json
import bcrypt
from backend.app.core.config import settings

URL = settings.SUPABASE_URL
KEY = settings.SUPABASE_KEY

HEADERS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}


def hash_pw(pwd: str) -> str:
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt(rounds=4)).decode()


def rest(method, path, data=None):
    req = urllib.request.Request(
        f"{URL}{path}",
        data=json.dumps(data).encode() if data else None,
        headers=HEADERS,
        method=method,
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        body = r.read().decode()
        if r.status < 300 and body:
            return json.loads(body)
        return [] if r.status < 300 else None


def seed():
    admin = rest("GET", "/rest/v1/users?username=eq.admin&select=id")
    if not admin:
        rest("POST", "/rest/v1/users", {
            "username": "admin",
            "password": hash_pw("admin123"),
            "name": "Administrator",
            "role": "admin",
        })
        print("Created admin / admin123")
    else:
        print("Admin already exists")

    faculty = rest("GET", "/rest/v1/users?username=eq.faculty&select=id")
    if not faculty:
        rest("POST", "/rest/v1/users", {
            "username": "faculty",
            "password": hash_pw("faculty123"),
            "name": "Faculty Member",
            "role": "faculty",
        })
        print("Created faculty / faculty123")
    else:
        print("Faculty already exists")

    student = rest("GET", "/rest/v1/students?roll_number=eq.CS001&select=id")
    if not student:
        rest("POST", "/rest/v1/students", {
            "name": "Test Student",
            "roll_number": "CS001",
            "department": "Computer Science",
            "semester": 3,
            "email": "student@test.com",
            "phone": "1234567890",
        })
        print("Created test student CS001")
    else:
        print("Test student already exists")

    print("Supabase seeding complete!")


if __name__ == "__main__":
    seed()
