-- Run this in your Supabase SQL Editor (Dashboard > SQL Editor > New Query)
-- This creates the tables needed by the AI Attendance System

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

-- Indexes
CREATE INDEX IF NOT EXISTS idx_students_roll_number ON public.students(roll_number);
CREATE INDEX IF NOT EXISTS idx_attendance_student_id ON public.attendance(student_id);
CREATE INDEX IF NOT EXISTS idx_attendance_date ON public.attendance(attendance_date);
CREATE INDEX IF NOT EXISTS idx_users_username ON public.users(username);

-- Seed data
INSERT INTO public.users (username, password, name, role)
VALUES ('admin', '$2b$12$ExampleHashedPasswordHere', 'Administrator', 'admin')
ON CONFLICT (username) DO NOTHING;

INSERT INTO public.users (username, password, name, role)
VALUES ('faculty', '$2b$12$ExampleHashedPasswordHere', 'Faculty Member', 'faculty')
ON CONFLICT (username) DO NOTHING;
