import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage } from "../api/client";

function Table({ title, children, empty }) {
  return <section className="panel detail-panel"><h2>{title}</h2>{children || <p className="empty-state">{empty}</p>}</section>;
}

export default function StudentDetailPage() {
  const { id } = useParams();
  const [student, setStudent] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    api.student(id).then(({ data }) => { if (active) setStudent(data.data); })
      .catch((requestError) => { if (active) setError(getErrorMessage(requestError)); });
    return () => { active = false; };
  }, [id]);

  if (error) return <div className="error-banner" role="alert">{error}</div>;
  if (!student) return <p className="loading-state">Loading student profile…</p>;
  return (
    <>
      <div className="page-heading">
        <div><p className="eyebrow">STUDENT PROFILE · {student.roll_number}</p><h1>{student.first_name} {student.last_name}</h1><p className="muted">{student.email}</p></div>
        <Link className="button button--outline" to={`/students/${id}/edit`}>Edit profile</Link>
      </div>
      <section className="panel profile-grid">
        <div><span className="detail-label">Department</span><strong>{student.department.name}</strong></div>
        <div><span className="detail-label">Semester</span><strong>{student.semester}</strong></div>
        <div><span className="detail-label">Status</span><span className={`badge badge--${student.status}`}>{student.status}</span></div>
        <div><span className="detail-label">Date of birth</span><strong>{student.dob}</strong></div>
        <div><span className="detail-label">Phone</span><strong>{student.phone || "—"}</strong></div>
        <div><span className="detail-label">Address</span><strong>{student.address || "—"}</strong></div>
      </section>
      <div className="detail-grid">
        <Table title="Enrolled courses" empty="No courses enrolled yet.">
          {student.courses.length > 0 && <ul className="course-list">{student.courses.map(({ course, enrollment_id }) => <li key={enrollment_id}><strong>{course.code}</strong><span>{course.title}</span></li>)}</ul>}
        </Table>
        <Table title="Attendance by course" empty="No classes yet.">
          {student.attendance.length > 0 && <div className="table-wrap"><table><caption className="sr-only">Attendance summary</caption><thead><tr><th scope="col">Course</th><th scope="col">Present</th><th scope="col">Attendance</th></tr></thead><tbody>{student.attendance.map((item) => <tr key={item.course.id}><td>{item.course.code}</td><td>{item.present}/{item.classes_held}</td><td>{item.percentage === null ? "No classes yet" : <>{item.percentage}% {item.is_low && <span className="badge badge--low">Low</span>}</>}</td></tr>)}</tbody></table></div>}
        </Table>
        <Table title="Marks and grades" empty="No marks entered yet.">
          {student.marks.length > 0 && <div className="table-wrap"><table><caption className="sr-only">Marks summary</caption><thead><tr><th scope="col">Course</th><th scope="col">Percentage</th><th scope="col">Grade</th></tr></thead><tbody>{student.marks.map((item) => <tr key={item.course.id}><td>{item.course.code}</td><td>{item.percentage === null ? "—" : `${item.percentage}%`}</td><td>{item.grade || "—"}</td></tr>)}</tbody></table></div>}
        </Table>
      </div>
    </>
  );
}
