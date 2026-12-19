from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, request
from sqlalchemy.orm import joinedload

from ..errors import AppError
from ..extensions import db
from ..http import load_json, success
from ..models import Attendance, Enrollment, Mark, Student
from ..security import role_required
from ..services import EXAM_TYPES, find_course
from ..validation import AttendanceSchema, MarksSchema

academic_bp = Blueprint("academic", __name__)


def parse_date(value):
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise AppError(400, "BAD_REQUEST", "date must use YYYY-MM-DD") from error
    if parsed > date.today():
        raise AppError(422, "VALIDATION_ERROR", "Future dates are not allowed", {
            "date": "Future dates are not allowed"
        })
    return parsed


@academic_bp.get("/attendance")
@role_required("admin")
def get_attendance():
    try:
        course_id = int(request.args["course_id"])
    except (KeyError, ValueError) as error:
        raise AppError(400, "BAD_REQUEST", "course_id is required") from error
    day = parse_date(request.args.get("date"))
    find_course(course_id)
    enrollments = Enrollment.query.join(Student).filter(
        Enrollment.course_id == course_id, Student.status == "active"
    ).options(joinedload(Enrollment.student)).order_by(Student.roll_number).all()
    records = []
    for enrollment in enrollments:
        saved = Attendance.query.filter_by(enrollment_id=enrollment.id, date=day).first()
        records.append({
            "student_id": enrollment.student_id,
            "roll_number": enrollment.student.roll_number,
            "name": f"{enrollment.student.first_name} {enrollment.student.last_name}",
            "status": saved.status if saved else None,
        })
    return success(records)


@academic_bp.put("/attendance")
@role_required("admin")
def save_attendance():
    values = load_json(AttendanceSchema())
    day = values["date"]
    if day > date.today():
        raise AppError(422, "VALIDATION_ERROR", "Future dates are not allowed", {
            "date": "Future dates are not allowed"
        })
    find_course(values["course_id"])
    roster = Enrollment.query.join(Student).filter(
        Enrollment.course_id == values["course_id"], Student.status == "active"
    ).all()
    active_ids = {row.student_id for row in roster}
    records = values["records"]
    ids = [record.get("student_id") for record in records]
    details = {}
    valid_ids = all(isinstance(item, int) and not isinstance(item, bool) for item in ids)
    if not valid_ids or len(ids) != len(set(item for item in ids if isinstance(item, int))):
        details["records"] = "Each student must appear exactly once"
    elif set(ids) != active_ids:
        details["records"] = "Attendance must include each actively enrolled student exactly once"
    for index, record in enumerate(records):
        if record.get("status") not in ("present", "absent"):
            details[f"records.{index}.status"] = "Select present or absent"
    if details:
        raise AppError(422, "VALIDATION_ERROR", "Please fix the highlighted fields", details)
    enrollment_by_student = {row.student_id: row for row in roster}
    for record in records:
        enrollment = enrollment_by_student[record["student_id"]]
        saved = Attendance.query.filter_by(enrollment_id=enrollment.id, date=day).first()
        if saved:
            saved.status = record["status"]
        else:
            db.session.add(Attendance(
                enrollment_id=enrollment.id, date=day, status=record["status"]
            ))
    db.session.commit()
    return success({"saved": len(records)})


@academic_bp.get("/marks")
@role_required("admin")
def get_marks():
    try:
        course_id = int(request.args["course_id"])
    except (KeyError, ValueError) as error:
        raise AppError(400, "BAD_REQUEST", "course_id is required") from error
    find_course(course_id)
    enrollments = Enrollment.query.join(Student).filter(
        Enrollment.course_id == course_id, Student.status == "active"
    ).options(joinedload(Enrollment.student), joinedload(Enrollment.marks)).order_by(
        Student.roll_number
    ).all()
    return success([marks_for_enrollment(enrollment) for enrollment in enrollments])


def marks_for_enrollment(enrollment):
    marks = {exam: None for exam in EXAM_TYPES}
    for mark in enrollment.marks:
        marks[mark.exam_type] = {
            "obtained": float(mark.obtained_marks), "max": mark.max_marks,
        }
    entered = [value for value in marks.values() if value is not None]
    percentage = round(
        sum(item["obtained"] for item in entered) /
        sum(item["max"] for item in entered) * 100, 1
    ) if entered else None
    from ..services import grade_for
    grade, _ = grade_for(percentage)
    student = enrollment.student
    return {
        "student_id": student.id,
        "roll_number": student.roll_number,
        "name": f"{student.first_name} {student.last_name}",
        "marks": marks, "percentage": percentage, "grade": grade,
    }


@academic_bp.put("/marks")
@role_required("admin")
def save_marks():
    values = load_json(MarksSchema())
    if values["exam_type"] not in EXAM_TYPES:
        raise AppError(422, "VALIDATION_ERROR", "Please fix the highlighted fields", {
            "exam_type": "Select a valid assessment type"
        })
    course = find_course(values["course_id"])
    roster = Enrollment.query.join(Student).filter(
        Enrollment.course_id == course.id, Student.status == "active"
    ).all()
    enrollment_by_student = {row.student_id: row for row in roster}
    records = values["records"]
    details = {}
    seen = set()
    for index, record in enumerate(records):
        student_id = record.get("student_id")
        if not isinstance(student_id, int) or isinstance(student_id, bool):
            details[f"records.{index}.student_id"] = "Select a valid student"
            continue
        try:
            obtained = Decimal(str(record.get("obtained_marks")))
        except (InvalidOperation, TypeError, ValueError):
            obtained = Decimal("-1")
        if student_id not in enrollment_by_student:
            details[f"records.{index}.student_id"] = "Student is not actively enrolled in this course"
        if student_id in seen:
            details[f"records.{index}.student_id"] = "Duplicate student"
        seen.add(student_id)
        if not obtained.is_finite() or obtained < 0 or obtained > values["max_marks"]:
            details[f"records.{index}.obtained_marks"] = (
                f"Marks must be between 0 and {values['max_marks']}"
            )
    if details:
        raise AppError(422, "VALIDATION_ERROR", "Please fix the highlighted fields", details)
    for record in records:
        enrollment = enrollment_by_student[record["student_id"]]
        saved = Mark.query.filter_by(
            enrollment_id=enrollment.id, exam_type=values["exam_type"]
        ).first()
        obtained = Decimal(str(record["obtained_marks"]))
        if saved:
            saved.max_marks = values["max_marks"]
            saved.obtained_marks = obtained
        else:
            db.session.add(Mark(
                enrollment_id=enrollment.id, exam_type=values["exam_type"],
                max_marks=values["max_marks"], obtained_marks=obtained,
            ))
    db.session.commit()
    return success({"saved": len(records)})
