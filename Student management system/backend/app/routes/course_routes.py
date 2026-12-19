from flask import Blueprint, request
from sqlalchemy import or_
from sqlalchemy.orm import joinedload

from ..errors import AppError
from ..extensions import db
from ..http import load_json, paginated, parse_page_args, success
from ..models import Course, Department, Enrollment, Student, User
from ..security import role_required
from ..services import (
    commit_or_raise_conflict, course_data, find_course, find_active_user,
)
from ..validation import CourseSchema, CourseUpdateSchema, EnrollmentSchema

course_bp = Blueprint("courses", __name__)


@course_bp.get("/courses")
@role_required("admin")
def list_courses():
    query = Course.query.options(
        joinedload(Course.department), joinedload(Course.enrollments)
    )
    search = request.args.get("q", "").strip()
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(Course.code.ilike(pattern), Course.title.ilike(pattern)))
    for key, column in (
        ("department_id", Course.department_id), ("semester", Course.semester)
    ):
        if request.args.get(key):
            try:
                query = query.filter(column == int(request.args[key]))
            except ValueError as error:
                raise AppError(400, "BAD_REQUEST", f"{key} must be an integer") from error
    query = query.order_by(Course.code)
    page, per_page = parse_page_args()
    return paginated(query, page, per_page, course_data)


@course_bp.post("/courses")
@role_required("admin")
def create_course():
    values = load_json(CourseSchema())
    values["code"] = values["code"].upper()
    if Course.query.filter_by(code=values["code"]).first():
        raise AppError(409, "CONFLICT", "Course code already exists",
                       {"code": "Course code already exists"})
    if db.session.get(Department, values["department_id"]) is None:
        raise AppError(422, "VALIDATION_ERROR", "Please fix the highlighted fields",
                       {"department_id": "Select a department"})
    course = Course(**values)
    db.session.add(course)
    commit_or_raise_conflict("Course code already exists", {"code": "Course code already exists"})
    return success(course_data(course), 201)


@course_bp.get("/courses/<int:course_id>")
@role_required("admin")
def get_course(course_id):
    course = find_course(course_id)
    return success(course_data(course))


@course_bp.put("/courses/<int:course_id>")
@role_required("admin")
def update_course(course_id):
    course = find_course(course_id)
    values = load_json(CourseUpdateSchema())
    if db.session.get(Department, values["department_id"]) is None:
        raise AppError(422, "VALIDATION_ERROR", "Please fix the highlighted fields",
                       {"department_id": "Select a department"})
    for key, value in values.items():
        setattr(course, key, value)
    db.session.commit()
    return success(course_data(course))


@course_bp.delete("/courses/<int:course_id>")
@role_required("admin")
def delete_course(course_id):
    course = find_course(course_id)
    if course.enrollments:
        raise AppError(409, "CONFLICT", "Cannot delete a course that has enrolled students")
    db.session.delete(course)
    db.session.commit()
    return success({"id": course_id, "message": "Course deleted"})


@course_bp.get("/courses/<int:course_id>/students")
@role_required("admin")
def course_students(course_id):
    course = find_course(course_id)
    return success([
        {
            "enrollment_id": enrollment.id,
            "student": {
                "id": enrollment.student.id,
                "roll_number": enrollment.student.roll_number,
                "first_name": enrollment.student.first_name,
                "last_name": enrollment.student.last_name,
            },
        }
        for enrollment in course.enrollments
    ])


@course_bp.post("/enrollments")
@role_required("admin")
def enroll_student():
    values = load_json(EnrollmentSchema())
    student_id, course_id = values["student_id"], values["course_id"]
    student = find_active_user(student_id)
    find_course(course_id)
    existing = Enrollment.query.filter_by(student_id=student.id, course_id=course_id).first()
    if existing:
        raise AppError(409, "CONFLICT", "Student is already enrolled in this course")
    enrollment = Enrollment(student_id=student.id, course_id=course_id)
    db.session.add(enrollment)
    commit_or_raise_conflict("Student is already enrolled in this course")
    return success({
        "id": enrollment.id, "student_id": student_id, "course_id": course_id,
        "enrolled_on": enrollment.enrolled_on.isoformat(),
    }, 201)


@course_bp.delete("/enrollments/<int:enrollment_id>")
@role_required("admin")
def unenroll_student(enrollment_id):
    enrollment = db.session.get(Enrollment, enrollment_id)
    if enrollment is None:
        raise AppError(404, "NOT_FOUND", "Enrollment not found")
    db.session.delete(enrollment)
    db.session.commit()
    return success({"id": enrollment_id, "message": "Enrollment deleted"})
