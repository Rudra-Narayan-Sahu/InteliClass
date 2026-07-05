"""Create tables in Supabase PostgreSQL (reads creds from settings)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from backend.app.core.config import settings
from backend.app.database.models import Base

TABLES_SQL = """
CREATE TABLE IF NOT EXISTS public.users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(200) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'faculty',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.students (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    roll_number VARCHAR(50) UNIQUE NOT NULL,
    department VARCHAR(100),
    semester INTEGER,
    email VARCHAR(200),
    phone VARCHAR(20),
    face_embedding TEXT,
    voice_embedding TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.attendance (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES public.students(id) ON DELETE CASCADE,
    attendance_date TIMESTAMPTZ DEFAULT NOW(),
    confidence_score FLOAT,
    status VARCHAR(20) DEFAULT 'present',
    verified_by_face INTEGER DEFAULT 0,
    verified_by_voice INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.logs (
    id SERIAL PRIMARY KEY,
    event VARCHAR(500) NOT NULL,
    level VARCHAR(20) DEFAULT 'info',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_students_roll_number ON public.students(roll_number);
CREATE INDEX IF NOT EXISTS idx_attendance_student_id ON public.attendance(student_id);
CREATE INDEX IF NOT EXISTS idx_attendance_date ON public.attendance(attendance_date);
CREATE INDEX IF NOT EXISTS idx_users_username ON public.users(username);
"""


def setup():
    eng = create_engine(settings.DATABASE_URL, connect_args={"connect_timeout": 10})
    with eng.connect() as conn:
        for stmt in TABLES_SQL.split(";"):
            stmt = stmt.strip()
            if stmt:
                conn.execute(text(stmt))
                conn.commit()

        result = conn.execute(
            text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
        )
        tables = [row[0] for row in result]
        print(f"Tables: {tables}")

    eng.dispose()
    print("Database setup complete!")


if __name__ == "__main__":
    setup()
