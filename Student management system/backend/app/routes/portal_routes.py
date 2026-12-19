from flask import Blueprint
from sqlalchemy import func

from ..errors import AppError
from ..extensions import db
from ..http import success
from ..models import Course, Department, Enrollment, Student
from ..security import current_user, role_required
from ..services import attendance_data, course_data, marks_data, student_data

portal_bp = Blueprint("portal", __name__)


@portal_bp.get("/me/profile")
@role_required("student")
def my_profile():
    user = current_user()
    if user.student is None:
        raise AppError(403, "FORBIDDEN", "Student profile not found")
    return success(student_data(user.student))


@portal_bp.get("/me/courses")
@role_required("student")
def my_courses():
    user = current_user()
    if user.student is None:
        raise AppError(403, "FORBIDDEN", "Student profile not found")
    return success([
        {"enrollment_id": item.id, "course": course_data(item.course)}
        for item in user.student.enrollments
    ])


@portal_bp.get("/me/attendance")
@role_required("student")
def my_attendance():
    user = current_user()
    if user.student is None:
        raise AppError(403, "FORBIDDEN", "Student profile not found")
    return success(attendance_data(user.student))


@portal_bp.get("/me/marks")
@role_required("student")
def my_marks():
    user = current_user()
    if user.student is None:
        raise AppError(403, "FORBIDDEN", "Student profile not found")
    return success(marks_data(user.student))


@portal_bp.get("/dashboard/stats")
@role_required("admin")
def dashboard_stats():
    active_students = Student.query.filter_by(status="active").count()
    students_by_department = db.session.query(
        Department.code, func.count(Student.id)
    ).outerjoin(Student, (Student.department_id == Department.id) &
                (Student.status == "active")).group_by(Department.id).order_by(
                    Department.code
                ).all()
    recent = Student.query.order_by(Student.created_at.desc()).limit(5).all()
    return success({
        "total_students": active_students,
        "total_courses": Course.query.count(),
        "total_enrollments": Enrollment.query.count(),
        "total_departments": Department.query.count(),
        "students_by_department": [
            {"code": code, "count": count} for code, count in students_by_department
        ],
        "recent_students": [{
            "id": student.id,
            "roll_number": student.roll_number,
            "name": f"{student.first_name} {student.last_name}",
            "department_code": student.department.code,
            "created_at": student.created_at.isoformat().replace("+00:00", "Z"),
        } for student in recent],
    })
