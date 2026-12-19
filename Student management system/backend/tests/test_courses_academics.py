from datetime import date, timedelta

from app.extensions import db
from app.models import Attendance, Enrollment, Mark, Student
from app.services import grade_for


def test_create_duplicate_course_code_returns_conflict(client, tokens):
    response = client.post("/api/v1/courses", headers=tokens["admin"], json={
        "code": "CS301", "title": "Another Course", "credits": 3,
        "semester": 2, "department_id": 1,
    })
    assert response.status_code == 409


def test_course_with_enrollments_cannot_be_deleted(client, tokens):
    response = client.delete("/api/v1/courses/1", headers=tokens["admin"])
    assert response.status_code == 409
    assert "enrolled students" in response.json["error"]["message"]


def test_empty_course_can_be_deleted(client, tokens):
    create = client.post("/api/v1/courses", headers=tokens["admin"], json={
        "code": "IS302", "title": "Web Systems", "credits": 3,
        "semester": 3, "department_id": 1,
    })
    course_id = create.json["data"]["id"]
    response = client.delete(f"/api/v1/courses/{course_id}", headers=tokens["admin"])
    assert response.status_code == 200


def test_duplicate_enrollment_returns_conflict(client, tokens):
    response = client.post("/api/v1/enrollments", headers=tokens["admin"], json={
        "student_id": 1, "course_id": 1,
    })
    assert response.status_code == 409


def test_unenroll_cascades_attendance_and_marks(client, app, tokens):
    with app.app_context():
        enrollment = Enrollment.query.one()
        db.session.add(Attendance(
            enrollment_id=enrollment.id, date=date.today(), status="present"
        ))
        db.session.add(Mark(
            enrollment_id=enrollment.id, exam_type="internal_1",
            max_marks=25, obtained_marks=20,
        ))
        db.session.commit()
        enrollment_id = enrollment.id
    response = client.delete(
        f"/api/v1/enrollments/{enrollment_id}", headers=tokens["admin"]
    )
    assert response.status_code == 200
    with app.app_context():
        assert Attendance.query.count() == 0
        assert Mark.query.count() == 0


def test_inactive_student_cannot_be_enrolled(client, app, tokens):
    with app.app_context():
        student = db.session.get(Student, 1)
        student.status = "inactive"
        student.user.is_active = False
        db.session.commit()
    response = client.post("/api/v1/enrollments", headers=tokens["admin"], json={
        "student_id": 1, "course_id": 1,
    })
    assert response.status_code == 422


def test_attendance_upsert_does_not_duplicate_rows(client, app, tokens):
    body = {"course_id": 1, "date": date.today().isoformat(),
            "records": [{"student_id": 1, "status": "present"}]}
    first = client.put("/api/v1/attendance", headers=tokens["admin"], json=body)
    body["records"][0]["status"] = "absent"
    second = client.put("/api/v1/attendance", headers=tokens["admin"], json=body)
    assert first.status_code == second.status_code == 200
    with app.app_context():
        assert Attendance.query.count() == 1
        assert Attendance.query.one().status == "absent"


def test_future_attendance_date_is_rejected(client, tokens):
    future = (date.today() + timedelta(days=1)).isoformat()
    response = client.put("/api/v1/attendance", headers=tokens["admin"], json={
        "course_id": 1, "date": future,
        "records": [{"student_id": 1, "status": "present"}],
    })
    assert response.status_code == 422


def test_invalid_attendance_roster_is_all_or_nothing(client, app, tokens):
    response = client.put("/api/v1/attendance", headers=tokens["admin"], json={
        "course_id": 1, "date": date.today().isoformat(),
        "records": [
            {"student_id": 1, "status": "present"},
            {"student_id": 999, "status": "absent"},
        ],
    })
    assert response.status_code == 422
    with app.app_context():
        assert Attendance.query.count() == 0


def test_marks_out_of_range_are_rejected(client, tokens):
    response = client.put("/api/v1/marks", headers=tokens["admin"], json={
        "course_id": 1, "exam_type": "internal_1", "max_marks": 25,
        "records": [{"student_id": 1, "obtained_marks": 26}],
    })
    assert response.status_code == 422


def test_no_marks_returns_null_percentage_and_grade(client, tokens):
    result = client.get(
        "/api/v1/marks?course_id=1", headers=tokens["admin"]
    ).json["data"][0]
    assert result["percentage"] is None
    assert result["grade"] is None


def test_marks_save_and_computed_grade(client, tokens):
    response = client.put("/api/v1/marks", headers=tokens["admin"], json={
        "course_id": 1, "exam_type": "internal_1", "max_marks": 25,
        "records": [{"student_id": 1, "obtained_marks": 22.5}],
    })
    assert response.status_code == 200
    result = client.get("/api/v1/marks?course_id=1", headers=tokens["admin"]).json["data"][0]
    assert result["percentage"] == 90.0
    assert result["grade"] == "O"


def test_malformed_json_returns_bad_request(client, tokens):
    response = client.post("/api/v1/students", headers={
        **tokens["admin"], "Content-Type": "application/json",
    }, data="{")
    assert response.status_code == 400
    assert response.json["error"]["code"] == "BAD_REQUEST"


def test_change_password_rejects_wrong_current_password(client, tokens):
    response = client.post("/api/v1/auth/change-password", headers=tokens["student"], json={
        "current_password": "wrong", "new_password": "NewPass123",
    })
    assert response.status_code == 422
    assert response.json["error"]["details"]["current_password"] == "Current password is incorrect"


def test_change_password_accepts_valid_credentials(client, tokens):
    changed = client.post("/api/v1/auth/change-password", headers=tokens["student"], json={
        "current_password": "Student@123", "new_password": "Updated123",
    })
    assert changed.status_code == 200
    login = client.post("/api/v1/auth/login", json={
        "email": "asha@test.test", "password": "Updated123",
    })
    assert login.status_code == 200


def test_grade_boundaries_and_empty_marks():
    assert grade_for(None) == (None, None)
    assert grade_for(90) == ("O", 10)
    assert grade_for(80) == ("A+", 9)
    assert grade_for(39.9) == ("F", 0)
