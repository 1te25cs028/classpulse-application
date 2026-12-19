from flask import Blueprint, current_app
from flask_jwt_extended import create_access_token, jwt_required
from werkzeug.security import check_password_hash

from ..errors import AppError
from ..extensions import db
from ..http import load_json, success
from ..models import Department, User
from ..security import current_user
from ..validation import LoginSchema, PasswordSchema

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/auth/login")
def login():
    values = load_json(LoginSchema())
    user = User.query.filter_by(email=values["email"].strip().lower()).first()
    if user is None or not user.is_active or not check_password_hash(
        user.password_hash, values["password"]
    ):
        current_app.logger.warning("Login rejected")
        raise AppError(401, "UNAUTHENTICATED", "Invalid email or password")
    token = create_access_token(
        identity=str(user.id), additional_claims={"role": user.role}
    )
    return success({
        "access_token": token,
        "user": {
            "id": user.id, "email": user.email, "role": user.role,
            "name": user.display_name,
        },
    })


@auth_bp.get("/auth/me")
@jwt_required()
def get_me():
    user = current_user()
    return success({
        "id": user.id, "email": user.email, "role": user.role,
        "name": user.display_name,
        "student_id": user.student.id if user.student else None,
    })


@auth_bp.post("/auth/change-password")
@jwt_required()
def change_password():
    values = load_json(PasswordSchema())
    user = current_user()
    if not check_password_hash(user.password_hash, values["current_password"]):
        raise AppError(
            422, "VALIDATION_ERROR", "Please fix the highlighted fields",
            {"current_password": "Current password is incorrect"},
        )
    user.set_password(values["new_password"])
    db.session.commit()
    return success({"message": "Password updated"})


@auth_bp.get("/departments")
@jwt_required()
def departments():
    values = [
        {"id": dept.id, "code": dept.code, "name": dept.name}
        for dept in Department.query.order_by(Department.name).all()
    ]
    return success(values)
