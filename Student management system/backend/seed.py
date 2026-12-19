import random
from datetime import date, timedelta
from decimal import Decimal

from app import create_app
from app.extensions import db
from app.models import Attendance, Course, Department, Enrollment, Mark, Student, User

app = create_app()

DEPARTMENTS = [
    ("CSE", "Computer Science and Engineering"),
    ("ISE", "Information Science and Engineering"),
    ("ECE", "Electronics and Communication"),
    ("ME", "Mechanical"),
    ("CE", "Civil"),
]
NAMES = [
    ("Asha", "Rao"), ("Ravi", "Kumar"), ("Meera", "Nair"), ("Arjun", "Shah"),
    ("Ananya", "Das"), ("Kiran", "Patel"), ("Diya", "Menon"), ("Rahul", "Iyer"),
    ("Sana", "Khan"), ("Nikhil", "Reddy"), ("Pooja", "Singh"), ("Vikram", "Joshi"),
    ("Neha", "Pillai"), ("Aditya", "Verma"), ("Isha", "Gupta"), ("Rohan", "Bose"),
    ("Kavya", "Rao"), ("Manoj", "Shetty"), ("Tara", "Mishra"), ("Aman", "Roy"),
    ("Nisha", "Kulkarni"), ("Dev", "Bhat"), ("Sara", "Fernandes"), ("Yash", "Naik"),
    ("Maya", "Chopra"), ("Om", "Desai"), ("Riya", "Ghosh"), ("Kabir", "Saxena"),
    ("Lina", "Mathew"), ("Irfan", "Ali"),
]
COURSES = [
    ("CS301", "Data Structures", 4, 3, "CSE"),
    ("CS302", "Database Systems", 4, 3, "CSE"),
    ("CS303", "Computer Networks", 3, 4, "CSE"),
    ("IS301", "Web Technologies", 3, 3, "ISE"),
    ("IS302", "Software Engineering", 3, 4, "ISE"),
    ("EC201", "Digital Electronics", 3, 2, "ECE"),
    ("EC301", "Signals and Systems", 4, 3, "ECE"),
    ("ME201", "Engineering Mechanics", 3, 2, "ME"),
    ("CE201", "Surveying", 3, 2, "CE"),
    ("MA201", "Discrete Mathematics", 3, 2, "CSE"),
]


def seed_database():
    random.seed(42)
    with app.app_context():
        db.drop_all()
        db.create_all()
        departments = {
            code: Department(code=code, name=name) for code, name in DEPARTMENTS
        }
        db.session.add_all(departments.values())
        admin = User(
            email="admin@sms.test", role="admin",
            display_name="SMS Administrator",
        )
        admin.set_password("Admin@123")
        db.session.add(admin)
        students = []
        for index, (first, last) in enumerate(NAMES, start=1):
            dept = DEPARTMENTS[(index - 1) % len(DEPARTMENTS)][0]
            user = User(
                email=f"{first.lower()}.{last.lower()}@sms.test",
                role="student", display_name=f"{first} {last}",
                is_active=index not in (29, 30),
            )
            user.set_password("Student@123")
            student = Student(
                user=user, roll_number=f"{dept[:2]}24{index:02d}",
                first_name=first, last_name=last,
                dob=date(2002 + index % 5, 1 + index % 12, 1 + index % 27),
                gender=("female", "male", "other")[index % 3],
                phone=f"98{index:08d}", address=f"{index} College Road",
                department=departments[dept], semester=1 + index % 6,
                admission_year=2022 + index % 4,
                status="active" if index not in (29, 30) else "inactive",
            )
            students.append(student)
            db.session.add(student)
        courses = []
        for code, title, credits, semester, dept_code in COURSES:
            course = Course(
                code=code, title=title, credits=credits, semester=semester,
                department=departments[dept_code],
                description=f"{title} course",
            )
            courses.append(course)
            db.session.add(course)
        db.session.flush()
        class_days = []
        cursor = date.today() - timedelta(days=1)
        while len(class_days) < 12:
            if cursor.weekday() < 5:
                class_days.append(cursor)
            cursor -= timedelta(days=1)
        for index, student in enumerate(students, start=1):
            if student.status != "active":
                continue
            available = [course for course in courses
                         if course.department_id == student.department_id]
            if not available:
                available = courses
            chosen = (available + courses)[: min(4, max(2, len(available)))]
            for course in chosen:
                enrollment = Enrollment(student=student, course=course)
                db.session.add(enrollment)
                db.session.flush()
                for day_number, class_day in enumerate(class_days):
                    absent = index % 7 == 0 and day_number % 3 == 0
                    db.session.add(Attendance(
                        enrollment=enrollment,
                        date=class_day,
                        status="absent" if absent else "present",
                    ))
                db.session.add(Mark(
                    enrollment=enrollment, exam_type="internal_1",
                    max_marks=25, obtained_marks=Decimal(str(12 + index % 14)),
                ))
                if index % 2 == 0:
                    db.session.add(Mark(
                        enrollment=enrollment, exam_type="internal_2",
                        max_marks=25, obtained_marks=Decimal(str(13 + index % 13)),
                    ))
        db.session.commit()
        app.logger.info("Seeded departments, admin, students, courses and demo records")


if __name__ == "__main__":
    seed_database()
