from app.extensions import db
from app.models import Student, User


def test_health_returns_documented_envelope(client):
    assert client.get("/api/v1/health").json == {"data": {"status": "ok"}}


def test_login_valid_credentials(client):
    response = client.post("/api/v1/auth/login", json={
        "email": "admin@test.test", "password": "Admin@123",
    })
    assert response.status_code == 200
    assert response.json["data"]["user"]["role"] == "admin"


def test_login_bad_password_is_generic(client):
    response = client.post("/api/v1/auth/login", json={
        "email": "admin@test.test", "password": "bad",
    })
    assert response.status_code == 401
    assert response.json["error"]["message"] == "Invalid email or password"


def test_inactive_account_cannot_login(client, app):
    with app.app_context():
        user = User.query.filter_by(email="asha@test.test").one()
        user.is_active = False
        db.session.commit()
    response = client.post("/api/v1/auth/login", json={
        "email": "asha@test.test", "password": "Student@123",
    })
    assert response.status_code == 401
    assert response.json["error"]["message"] == "Invalid email or password"


def test_protected_api_requires_token(client):
    assert client.get("/api/v1/students").status_code == 401


def test_student_cannot_list_students(client, tokens):
    assert client.get("/api/v1/students", headers=tokens["student"]).status_code == 403


def test_student_cannot_read_other_student(client, tokens):
    response = client.get("/api/v1/students/1", headers=tokens["student"])
    assert response.status_code == 403


def test_student_profile_uses_token_identity(client, tokens):
    response = client.get("/api/v1/me/profile", headers=tokens["student"])
    assert response.status_code == 200
    assert response.json["data"]["roll_number"] == "CS2401"


def test_admin_cannot_use_student_portal(client, tokens):
    assert client.get("/api/v1/me/profile", headers=tokens["admin"]).status_code == 403


def test_admin_create_student_returns_one_time_password(client, tokens, student_payload):
    response = client.post("/api/v1/students", headers=tokens["admin"], json=student_payload)
    assert response.status_code == 201
    assert response.json["data"]["temp_password"]
    assert "password_hash" not in response.json["data"]


def test_create_student_duplicate_email_returns_field_error(client, tokens, student_payload):
    student_payload["email"] = "asha@test.test"
    response = client.post("/api/v1/students", headers=tokens["admin"], json=student_payload)
    assert response.status_code == 409
    assert response.json["error"]["details"]["email"] == "Email already exists"


def test_create_student_duplicate_roll_returns_conflict(client, tokens, student_payload):
    student_payload["roll_number"] = "CS2401"
    response = client.post("/api/v1/students", headers=tokens["admin"], json=student_payload)
    assert response.status_code == 409
    assert response.json["error"]["details"]["roll_number"] == "Roll number already exists"


def test_create_student_invalid_semester_returns_field_error(client, tokens, student_payload):
    student_payload["semester"] = 9
    response = client.post("/api/v1/students", headers=tokens["admin"], json=student_payload)
    assert response.status_code == 422
    assert "semester" in response.json["error"]["details"]


def test_update_student_keeps_roll_number_and_updates_login_email(client, tokens):
    response = client.put("/api/v1/students/1", headers=tokens["admin"], json={
        "first_name": "Asha", "last_name": "Rao",
        "email": "asha.updated@test.test", "dob": "2005-03-14", "gender": "female",
        "phone": None, "address": None, "department_id": 1, "semester": 3,
        "admission_year": 2024,
    })
    assert response.status_code == 200
    assert response.json["data"]["roll_number"] == "CS2401"
    assert response.json["data"]["email"] == "asha.updated@test.test"


def test_student_pagination_returns_meta(client, tokens):
    response = client.get("/api/v1/students?page=1&per_page=1", headers=tokens["admin"])
    assert response.status_code == 200
    assert response.json["meta"] == {"page": 1, "per_page": 1, "total": 1, "pages": 1}


def test_student_search_matches_roll_number(client, tokens):
    response = client.get("/api/v1/students?q=cs2401", headers=tokens["admin"])
    assert response.json["meta"]["total"] == 1


def test_deactivate_student_blocks_login(client, tokens):
    response = client.delete("/api/v1/students/1", headers=tokens["admin"])
    assert response.json["data"]["status"] == "inactive"
    login = client.post("/api/v1/auth/login", json={
        "email": "asha@test.test", "password": "Student@123",
    })
    assert login.status_code == 401


def test_reactivate_student_allows_login_again(client, tokens):
    client.delete("/api/v1/students/1", headers=tokens["admin"])
    response = client.post("/api/v1/students/1/reactivate", headers=tokens["admin"])
    assert response.status_code == 200
    login = client.post("/api/v1/auth/login", json={
        "email": "asha@test.test", "password": "Student@123",
    })
    assert login.status_code == 200
