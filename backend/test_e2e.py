"""End-to-end tests for the AI Attendance System API."""
import requests
import sys

BASE = "http://localhost:8000"


def test_health():
    r = requests.get(f"{BASE}/health", timeout=5)
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    print(f"[PASS] Health: {data['data']['database']}")
    return True


def test_login():
    r = requests.post(f"{BASE}/api/login", json={"username": "admin", "password": "admin123"}, timeout=5)
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    token = data["data"]["access_token"]
    print(f"[PASS] Login: user_id={data['data']['user_id']}, role={data['data']['role']}")
    return token


def test_student_registration(token):
    headers = {"Authorization": f"Bearer {token}"}
    import time
    unique_roll = f"CS{int(time.time()) % 100000}"
    payload = {
        "name": "Alice Wonderland",
        "roll_number": unique_roll,
        "department": "Computer Science",
        "semester": 3,
        "email": "alice@test.com",
        "phone": "1111111111",
    }
    r = requests.post(f"{BASE}/api/student/register", headers=headers, json=payload, timeout=5)
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    student_id = data["data"]["id"]
    print(f"[PASS] Student registered: ID={student_id}, name={data['data']['name']}")
    return student_id


def test_list_students(token):
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{BASE}/api/student/all", headers=headers, timeout=5)
    assert r.status_code == 200
    data = r.json()
    assert len(data["data"]) >= 1
    print(f"[PASS] List students: {len(data['data'])} students found")
    return True


def test_attendance_rejection_no_biometrics(token, student_id):
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.post(f"{BASE}/api/attendance/mark", headers=headers, data={"student_id": student_id}, timeout=5)
    assert r.status_code == 400
    detail = r.json().get("detail", "")
    print(f"[PASS] Attendance rejection (no bio): {detail}")
    return True


def test_get_student(token, student_id):
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{BASE}/api/student/{student_id}", headers=headers, timeout=5)
    assert r.status_code == 200
    data = r.json()
    assert data["data"]["id"] == student_id
    print(f"[PASS] Get student {student_id}: {data['data']['name']}")
    return True


def run_all():
    tests = [
        ("Health Check", test_health),
        ("Login", lambda: test_login()),
    ]

    token = None
    passed = 0
    failed = 0

    try:
        token = test_login()
        passed += 1
        print(f"  -> Login OK")
    except Exception as e:
        print(f"[FAIL] Login: {e}")
        failed += 1
        print("Cannot continue without authentication.")
        sys.exit(1)

    tests_with_token = [
        ("Student Registration", lambda: test_student_registration(token)),
    ]

    student_id = None
    try:
        student_id = test_student_registration(token)
        passed += 1
    except Exception as e:
        print(f"[FAIL] Student registration: {e}")
        failed += 1

    if student_id:
        for name, fn in [
            ("List Students", lambda: test_list_students(token)),
            ("Get Student", lambda: test_get_student(token, student_id)),
            ("Attendance Rejection (no bio)", lambda: test_attendance_rejection_no_biometrics(token, student_id)),
        ]:
            try:
                fn()
                passed += 1
                print(f"  -> {name} OK")
            except Exception as e:
                print(f"[FAIL] {name}: {e}")
                failed += 1

    print(f"\n{'='*40}")
    print(f"Results: {passed} passed, {failed} failed out of {passed + failed} tests")
    return failed == 0


if __name__ == "__main__":
    success = run_all()
    sys.exit(0 if success else 1)
