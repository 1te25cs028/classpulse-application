from datetime import date

import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Course, Department, Enrollment, Student, User


@pytest.fixture
def app():
    application = create_app(TestConfig)
    with application.app_context():
        db.drop_all()
        db.create_all()
        dept = Department(code="CSE", name="Computer Science")
        admin = User(email="admin@test.test", role="admin", display_name="Admin")
        admin.set_password("Admin@123")
        student_user = User(
            email="asha@test.test", role="student", display_name="Asha Rao"
        )
        student_user.set_password("Student@123")
        student = Student(
            user=student_user, roll_number="CS2401", first_name="Asha",
            last_name="Rao", dob=date(2005, 3, 14),
            gender="female", department=dept, semester=3, admission_year=2024,
        )
        course = Course(
            code="CS301", title="Data Structures", credits=4, semester=3,
            department=dept,
        )
        db.session.add_all([dept, admin, student, course])
        db.session.flush()
        db.session.add(Enrollment(student=student, course=course))
        db.session.commit()
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def tokens(client):
    admin = client.post("/api/v1/auth/login", json={
        "email": "admin@test.test", "password": "Admin@123",
    }).json["data"]["access_token"]
    student = client.post("/api/v1/auth/login", json={
        "email": "asha@test.test", "password": "Student@123",
    }).json["data"]["access_token"]
    return {
        "admin": {"Authorization": f"Bearer {admin}"},
        "student": {"Authorization": f"Bearer {student}"},
    }


@pytest.fixture
def student_payload():
    return {
        "roll_number": "IS2402", "first_name": "Ravi", "last_name": "Kumar",
        "email": "ravi@test.test", "dob": "2005-01-01", "gender": "male",
        "phone": "9876543210", "address": "College Road", "department_id": 1,
        "semester": 3, "admission_year": 2024,
    }
