import streamlit as st
import requests
from PIL import Image
import io

import os

API_BASE = os.getenv("API_BASE_URL", os.getenv("BACKEND_URL", "http://localhost:8001"))

if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None


def api_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def api_call(method, path, **kwargs):
    url = f"{API_BASE}{path}"
    headers = api_headers()
    if "headers" in kwargs:
        headers.update(kwargs.pop("headers"))
    try:
        resp = requests.request(method, url, headers=headers, timeout=30, **kwargs)
        return resp.json() if resp.status_code < 500 else {"success": False, "message": "Server error", "data": None}
    except requests.exceptions.ConnectionError:
        return {"success": False, "message": "Cannot connect to backend server.", "data": None}


st.set_page_config(page_title="AI Attendance System", layout="wide")

st.markdown("<h1 style='text-align: center;'>AI Attendance System</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>Face + Voice Biometric Attendance</p>", unsafe_allow_html=True)

menu = st.sidebar.selectbox(
    "Navigation",
    ["Login", "Register Student", "Mark Attendance", "Today's Attendance", "Attendance Report"],
)

if menu == "Login":
    st.header("Login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary")

    if submitted:
        result = api_call("POST", "/api/login", json={"username": username, "password": password})
        if result.get("success"):
            data = result["data"]
            st.session_state.token = data["access_token"]
            st.session_state.user = data
            st.success(f"Welcome {data['name']}!")
            st.rerun()
        else:
            st.error(result.get("message", "Login failed."))

    if st.session_state.token:
        if st.button("Logout"):
            st.session_state.token = None
            st.session_state.user = None
            st.rerun()

elif menu == "Register Student":
    if not st.session_state.token:
        st.warning("Please login first.")
        st.stop()

    st.header("Register New Student")
    with st.form("register_student_form"):
        name = st.text_input("Full Name")
        roll_number = st.text_input("Roll Number")
        department = st.text_input("Department")
        semester = st.number_input("Semester", min_value=1, max_value=10, value=1)
        email = st.text_input("Email")
        phone = st.text_input("Phone")
        submitted = st.form_submit_button("Register", type="primary")

    if submitted:
        result = api_call(
            "POST", "/api/student/register",
            json={"name": name, "roll_number": roll_number, "department": department,
                  "semester": semester, "email": email, "phone": phone},
        )
        if result.get("success"):
            st.success(f"Student {name} registered! ID: {result['data']['id']}")
        else:
            st.error(result.get("message", "Registration failed."))

    st.divider()
    st.subheader("Register Face Embedding")
    col1, col2 = st.columns(2)
    with col1:
        sid = st.number_input("Student ID", min_value=1, step=1)
        face_img = st.camera_input("Capture Face")
        if face_img and st.button("Register Face"):
            files = {"file": ("face.jpg", face_img.getvalue(), "image/jpeg")}
            result = api_call("POST", f"/api/student/register-face/{sid}", files=files)
            if result.get("success"):
                st.success("Face registered!")
            else:
                st.error(result.get("message", "Face registration failed."))

    with col2:
        sid2 = st.number_input("Student ID for Voice", min_value=1, step=1, key="voice_sid")
        audio = st.audio_input("Record Voice")
        if audio and st.button("Register Voice"):
            files = {"file": ("voice.wav", audio.getvalue(), "audio/wav")}
            result = api_call("POST", f"/api/student/register-voice/{sid2}", files=files)
            if result.get("success"):
                st.success("Voice registered!")
            else:
                st.error(result.get("message", "Voice registration failed."))

elif menu == "Mark Attendance":
    if not st.session_state.token:
        st.warning("Please login first.")
        st.stop()

    st.header("Mark Attendance")
    st.markdown("Capture your face and/or record your voice to mark attendance.")

    with st.form("attendance_form"):
        student_id = st.number_input("Student ID / Roll Number", min_value=1, step=1)
        face_capture = st.camera_input("Capture Face (optional)")
        voice_capture = st.audio_input("Record Voice (optional)")
        submitted = st.form_submit_button("Mark Attendance", type="primary", use_container_width=True)

    if submitted:
        files = {}
        if face_capture:
            files["face_image"] = ("face.jpg", face_capture.getvalue(), "image/jpeg")
        if voice_capture:
            files["voice_audio"] = ("voice.wav", voice_capture.getvalue(), "audio/wav")

        if not files:
            st.error("Please provide at least face or voice.")
        else:
            result = api_call("POST", f"/api/attendance/mark?student_id={student_id}", files=files)
            if result.get("success"):
                data = result["data"]
                st.balloons()
                st.success(f"Attendance marked! Confidence: {data.get('confidence_score', 0)*100:.1f}%")
                st.json(data)
            else:
                st.error(result.get("message", "Attendance failed."))

elif menu == "Today's Attendance":
    if not st.session_state.token:
        st.warning("Please login first.")
        st.stop()

    st.header("Today's Attendance")
    if st.button("Refresh", type="primary"):
        st.rerun()

    result = api_call("GET", "/api/attendance/today")
    if result.get("success"):
        records = result.get("data", [])
        if records:
            st.dataframe(records, use_container_width=True)
            st.info(f"Total today: {len(records)}")
        else:
            st.info("No attendance records for today.")
    else:
        st.error(result.get("message", "Failed to fetch records."))

elif menu == "Attendance Report":
    if not st.session_state.token:
        st.warning("Please login first.")
        st.stop()

    st.header("Attendance Report")
    col1, col2 = st.columns(2)
    with col1:
        start = st.date_input("Start Date")
    with col2:
        end = st.date_input("End Date")

    if st.button("Generate Report", type="primary"):
        params = {}
        if start:
            params["start_date"] = start.isoformat()
        if end:
            params["end_date"] = end.isoformat()
        result = api_call("GET", "/api/attendance/report", params=params)
        if result.get("success"):
            records = result.get("data", [])
            if records:
                st.dataframe(records, use_container_width=True)
                st.info(f"Total records: {len(records)}")
            else:
                st.info("No records found.")
        else:
            st.error(result.get("message", "Failed to fetch report."))
