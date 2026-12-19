from datetime import date

from marshmallow import Schema, ValidationError, fields, validate, validates_schema

EMAIL = validate.Regexp(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", error="Enter a valid email address")
NAME = validate.Regexp(
    r"^[A-Za-z .'-]{1,50}$", error="Enter a valid name"
)
PASSWORD = validate.Regexp(
    r"^(?=.*[A-Za-z])(?=.*\d).{8,}$",
    error="Password must be 8+ characters with a letter and a number",
)


class LoginSchema(Schema):
    email = fields.String(required=True, validate=[validate.Length(max=120), EMAIL])
    password = fields.String(required=True, load_only=True)


class PasswordSchema(Schema):
    current_password = fields.String(required=True, load_only=True)
    new_password = fields.String(required=True, load_only=True, validate=PASSWORD)


class StudentSchema(Schema):
    roll_number = fields.String(required=True, validate=validate.Regexp(
        r"^[A-Z0-9]{6,15}$", error="Roll number must be 6-15 characters (A-Z, 0-9)"
    ))
    first_name = fields.String(required=True, validate=NAME)
    last_name = fields.String(required=True, validate=NAME)
    email = fields.String(required=True, validate=[validate.Length(max=120), EMAIL])
    dob = fields.Date(required=True)
    gender = fields.String(required=True, validate=validate.OneOf(
        ["male", "female", "other"], error="Select a gender"
    ))
    phone = fields.String(allow_none=True, load_default=None, validate=validate.Regexp(
        r"^[6-9]\d{9}$", error="Enter a 10-digit mobile number"
    ))
    address = fields.String(allow_none=True, load_default=None, validate=validate.Length(
        max=255, error="Address is too long"
    ))
    department_id = fields.Integer(required=True, validate=validate.Range(min=1))
    semester = fields.Integer(required=True, validate=validate.Range(
        min=1, max=8, error="Semester must be between 1 and 8"
    ))
    admission_year = fields.Integer(required=True, validate=validate.Range(
        min=2000, max=date.today().year, error="Enter a valid admission year"
    ))

    @validates_schema
    def validate_student(self, data, **kwargs):
        birth = data.get("dob")
        if birth:
            today = date.today()
            age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
            if not 16 <= age <= 60:
                raise ValidationError({"dob": ["Date of birth must give an age between 16 and 60"]})


class StudentUpdateSchema(StudentSchema):
    roll_number = fields.String(dump_only=True)


class CourseSchema(Schema):
    code = fields.String(required=True, validate=validate.Regexp(
        r"^[A-Za-z]{2,4}\d{3}$", error="Code looks like CS301"
    ))
    title = fields.String(required=True, validate=validate.Length(
        min=3, max=100, error="Title must be 3-100 characters"
    ))
    credits = fields.Integer(required=True, validate=validate.Range(
        min=1, max=6, error="Credits must be between 1 and 6"
    ))
    department_id = fields.Integer(required=True, validate=validate.Range(min=1))
    semester = fields.Integer(required=True, validate=validate.Range(min=1, max=8))
    description = fields.String(allow_none=True, load_default=None, validate=validate.Length(max=500))


class CourseUpdateSchema(CourseSchema):
    code = fields.String(dump_only=True)


class EnrollmentSchema(Schema):
    student_id = fields.Integer(required=True, validate=validate.Range(min=1))
    course_id = fields.Integer(required=True, validate=validate.Range(min=1))


class AttendanceSchema(Schema):
    course_id = fields.Integer(required=True)
    date = fields.Date(required=True)
    records = fields.List(fields.Dict(), required=True)


class MarksSchema(Schema):
    course_id = fields.Integer(required=True)
    exam_type = fields.String(required=True)
    max_marks = fields.Integer(required=True, validate=validate.Range(
        min=1, max=100, error="Max marks must be 1-100"
    ))
    records = fields.List(fields.Dict(), required=True)
