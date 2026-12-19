import secrets

from flask import Blueprint, request
from sqlalchemy import or_
from sqlalchemy.orm import joinedload

from ..errors import AppError
from ..extensions import db
from ..http import load_json, paginated, parse_page_args, success
from ..models import Department, Student, User, utcnow
from ..security import role_required
from ..services import (
    attendance_data, commit_or_raise_conflict, find_student, marks_data,
    student_data,
)
from ..validation import StudentSchema, StudentUpdateSchema

student_bp = Blueprint("students", __name__)


@student_bp.get("/students")
@role_required("admin")
def list_students():
    query = Student.query.join(User).options(
        joinedload(Student.department), joinedload(Student.user)
    )
    search = request.args.get("q", "").strip()
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(
            Student.first_name.ilike(pattern), Student.last_name.ilike(pattern),
            Student.roll_number.ilike(pattern), User.email.ilike(pattern),
        ))
    for key, column in (
        ("department_id", Student.department_id),
        ("semester", Student.semester),
    ):
        if request.args.get(key):
            try:
                query = query.filter(column == int(request.args[key]))
            except ValueError as error:
                raise AppError(400, "BAD_REQUEST", f"{key} must be an integer") from error
    status = request.args.get("status")
    if status:
        if status not in ("active", "inactive"):
            raise AppError(400, "BAD_REQUEST", "status must be active or inactive")
        query = query.filter(Student.status == status)
    sort = request.args.get("sort", "name")
    descending = sort.startswith("-")
    sort_field = sort[1:] if descending else sort
    columns = {
        "name": (Student.first_name, Student.last_name),
        "roll_number": (Student.roll_number,),
        "semester": (Student.semester,),
    }
    if sort_field not in columns:
        raise AppError(400, "BAD_REQUEST", "sort must be name, roll_number or semester")
    for column in columns[sort_field]:
        query = query.order_by(column.desc() if descending else column.asc())
    page, per_page = parse_page_args()
    return paginated(query, page, per_page, student_data)


@student_bp.post("/students")
@role_required("admin")
def create_student():
    values = load_json(StudentSchema())
    roll = values["roll_number"]
    email = values["email"].strip().lower()
    details = {}
    if Student.query.filter_by(roll_number=roll).first():
        details["roll_number"] = "Roll number already exists"
    if User.query.filter_by(email=email).first():
        details["email"] = "Email already exists"
    if details:
        raise AppError(409, "CONFLICT", "Student already exists", details)
    if db.session.get(Department, values["department_id"]) is None:
        raise AppError(422, "VALIDATION_ERROR", "Please fix the highlighted fields",
                       {"department_id": "Select a department"})
    temp_password = secrets.token_urlsafe(8) + "A1"
    user = User(
        email=email, role="student",
        display_name=f"{values['first_name']} {values['last_name']}",
    )
    user.set_password(temp_password)
    student_values = {key: value for key, value in values.items() if key != "email"}
    student = Student(**student_values, user=user)
    db.session.add(student)
    commit_or_raise_conflict("Student already exists", {
        "roll_number": "Roll number already exists", "email": "Email already exists"
    })
    return success({**student_data(student), "temp_password": temp_password}, 201)


@student_bp.get("/students/<int:student_id>")
@role_required("admin")
def get_student(student_id):
    student = find_student(student_id)
    data = student_data(student)
    data["courses"] = [
        {"enrollment_id": enrollment.id, "course": {
            "id": enrollment.course.id, "code": enrollment.course.code,
            "title": enrollment.course.title,
        }}
        for enrollment in student.enrollments
    ]
    data["attendance"] = attendance_data(student)
    data["marks"] = marks_data(student)
    return success(data)


@student_bp.put("/students/<int:student_id>")
@role_required("admin")
def update_student(student_id):
    student = find_student(student_id)
    values = load_json(StudentUpdateSchema())
    email = values["email"].strip().lower()
    duplicate = User.query.filter(User.email == email, User.id != student.user_id).first()
    if duplicate:
        raise AppError(409, "CONFLICT", "Email already exists",
                       {"email": "Email already exists"})
    if db.session.get(Department, values["department_id"]) is None:
        raise AppError(422, "VALIDATION_ERROR", "Please fix the highlighted fields",
                       {"department_id": "Select a department"})
    for key, value in values.items():
        if key != "email":
            setattr(student, key, value)
    student.updated_at = utcnow()
    student.user.email = email
    student.user.display_name = f"{student.first_name} {student.last_name}"
    commit_or_raise_conflict("Email already exists", {"email": "Email already exists"})
    return success(student_data(student))


@student_bp.delete("/students/<int:student_id>")
@role_required("admin")
def deactivate_student(student_id):
    student = find_student(student_id)
    student.status = "inactive"
    student.user.is_active = False
    db.session.commit()
    return success({"id": student.id, "status": "inactive"})


@student_bp.post("/students/<int:student_id>/reactivate")
@role_required("admin")
def reactivate_student(student_id):
    student = find_student(student_id)
    student.status = "active"
    student.user.is_active = True
    db.session.commit()
    return success({"id": student.id, "status": "active"})


@student_bp.get("/students/<int:student_id>/courses")
@role_required("admin")
def student_courses(student_id):
    student = find_student(student_id)
    return success([
        {"enrollment_id": item.id, "course": {
            "id": item.course.id, "code": item.course.code, "title": item.course.title,
        }} for item in student.enrollments
    ])


@student_bp.get("/students/<int:student_id>/attendance-summary")
@role_required("admin")
def student_attendance(student_id):
    return success(attendance_data(find_student(student_id)))


@student_bp.get("/students/<int:student_id>/marks")
@role_required("admin")
def student_marks(student_id):
    return success(marks_data(find_student(student_id)))
