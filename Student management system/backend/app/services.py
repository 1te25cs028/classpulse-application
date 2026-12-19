from .errors import AppError
from .extensions import db
from .models import Attendance, Course, Enrollment, Mark, Student, User

EXAM_TYPES = ("internal_1", "internal_2", "assignment", "final")


def iso_datetime(value):
    if value is None:
        return None
    if value.tzinfo is None:
        return value.isoformat() + "Z"
    return value.isoformat().replace("+00:00", "Z")


def student_data(student):
    department = student.department
    return {
        "id": student.id,
        "roll_number": student.roll_number,
        "first_name": student.first_name,
        "last_name": student.last_name,
        "email": student.user.email,
        "dob": student.dob.isoformat(),
        "gender": student.gender,
        "phone": student.phone,
        "address": student.address,
        "department": {"id": department.id, "code": department.code, "name": department.name},
        "semester": student.semester,
        "admission_year": student.admission_year,
        "status": student.status,
        "created_at": iso_datetime(student.created_at),
    }


def course_data(course):
    department = course.department
    return {
        "id": course.id,
        "code": course.code,
        "title": course.title,
        "credits": course.credits,
        "semester": course.semester,
        "description": course.description,
        "department": {"id": department.id, "code": department.code, "name": department.name},
        "enrollment_count": len(course.enrollments),
    }


def attendance_data(student):
    summaries = []
    for enrollment in student.enrollments:
        held = len(enrollment.attendance)
        present = sum(record.status == "present" for record in enrollment.attendance)
        percentage = round(present / held * 100, 1) if held else None
        summaries.append({
            "course": course_brief(enrollment.course),
            "classes_held": held,
            "present": present,
            "percentage": percentage,
            "is_low": bool(percentage is not None and percentage < 75),
        })
    return summaries


def marks_data(student):
    summaries = []
    for enrollment in student.enrollments:
        marks = {exam: None for exam in EXAM_TYPES}
        for mark in enrollment.marks:
            marks[mark.exam_type] = {
                "obtained": float(mark.obtained_marks),
                "max": mark.max_marks,
            }
        entered = [value for value in marks.values() if value is not None]
        percentage = round(
            sum(value["obtained"] for value in entered) /
            sum(value["max"] for value in entered) * 100, 1
        ) if entered else None
        grade, points = grade_for(percentage)
        summaries.append({
            "course": course_brief(enrollment.course),
            "marks": marks,
            "percentage": percentage,
            "grade": grade,
            "grade_points": points,
        })
    return summaries


def course_brief(course):
    return {"id": course.id, "code": course.code, "title": course.title}


def grade_for(percentage):
    if percentage is None:
        return None, None
    for threshold, grade, points in (
        (90, "O", 10), (80, "A+", 9), (70, "A", 8),
        (60, "B+", 7), (50, "B", 6), (40, "C", 5),
    ):
        if percentage >= threshold:
            return grade, points
    return "F", 0


def commit_or_raise_conflict(message, details=None):
    try:
        db.session.commit()
    except Exception as error:
        db.session.rollback()
        if "UNIQUE constraint failed" in str(error):
            raise AppError(409, "CONFLICT", message, details) from error
        raise


def find_student(student_id):
    student = db.session.get(Student, student_id)
    if student is None:
        raise AppError(404, "NOT_FOUND", "Student not found")
    return student


def find_course(course_id):
    course = db.session.get(Course, course_id)
    if course is None:
        raise AppError(404, "NOT_FOUND", "Course not found")
    return course


def find_active_user(student_id):
    student = find_student(student_id)
    user = db.session.get(User, student.user_id)
    if student.status != "active" or not user.is_active:
        raise AppError(422, "VALIDATION_ERROR", "Inactive students cannot be enrolled")
    return student
