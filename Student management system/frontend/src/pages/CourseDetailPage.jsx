import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage } from "../api/client";
import { useToast } from "../context/ToastContext";

export default function CourseDetailPage() {
  const { id } = useParams();
  const [course, setCourse] = useState(null);
  const [enrollments, setEnrollments] = useState([]);
  const [students, setStudents] = useState([]);
  const [studentId, setStudentId] = useState("");
  const [studentQuery, setStudentQuery] = useState("");
  const [studentSearch, setStudentSearch] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const toast = useToast();

  async function load() {
    const [courseResult, rosterResult] = await Promise.all([
      api.course(id), api.courseStudents(id),
    ]);
    setCourse(courseResult.data.data);
    setEnrollments(rosterResult.data.data);
  }

  useEffect(() => {
    let active = true;
    Promise.all([api.course(id), api.courseStudents(id)])
      .then(([courseResult, rosterResult]) => {
        if (!active) return;
        setCourse(courseResult.data.data);
        setEnrollments(rosterResult.data.data);
      }).catch((requestError) => { if (active) setError(getErrorMessage(requestError)); });
    return () => { active = false; };
  }, [id]);

  useEffect(() => {
    const timer = window.setTimeout(() => setStudentSearch(studentQuery), 300);
    return () => window.clearTimeout(timer);
  }, [studentQuery]);

  useEffect(() => {
    let active = true;
    api.students({ q: studentSearch || undefined, status: "active", per_page: 50, page: 1 })
      .then(({ data }) => {
        if (!active) return;
        const enrolledIds = new Set(enrollments.map((item) => item.student.id));
        setStudents(data.data.filter((item) => !enrolledIds.has(item.id)));
      }).catch((requestError) => { if (active) setError(getErrorMessage(requestError)); });
    return () => { active = false; };
  }, [id, studentSearch, enrollments]);

  async function enroll(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api.enroll({ student_id: Number(studentId), course_id: Number(id) });
      await load();
      setStudentId("");
      toast("Student enrolled");
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally { setBusy(false); }
  }

  async function unenroll(item) {
    const { student } = item;
    if (!window.confirm(`Unenroll ${student.first_name} ${student.last_name}? Their attendance and marks for this course will also be deleted.`)) return;
    try {
      await api.unenroll(item.enrollment_id);
      await load();
      toast("Student unenrolled");
    } catch (requestError) { toast(getErrorMessage(requestError), "error"); }
  }

  if (error && !course) return <div className="error-banner" role="alert">{error}</div>;
  if (!course) return <p className="loading-state">Loading course…</p>;
  return (
    <>
      <div className="page-heading"><div><p className="eyebrow">{course.department.code} · SEMESTER {course.semester}</p><h1>{course.code}</h1><p className="muted">{course.title} · {course.credits} credits</p></div><Link className="button button--outline" to={`/courses/${id}/edit`}>Edit course</Link></div>
      <div className="course-detail-grid">
        <section className="panel"><div className="section-heading"><div><p className="eyebrow">ENROLLMENT</p><h2>{enrollments.length} students</h2></div></div>
          {enrollments.length ? <div className="table-wrap"><table><caption className="sr-only">Enrolled students</caption><thead><tr><th scope="col">Roll number</th><th scope="col">Student</th><th scope="col">Action</th></tr></thead><tbody>{enrollments.map((item) => <tr key={item.enrollment_id}><td>{item.student.roll_number}</td><td><Link to={`/students/${item.student.id}`}>{item.student.first_name} {item.student.last_name}</Link></td><td><button className="text-button text-button--danger" onClick={() => unenroll(item)}>Unenroll</button></td></tr>)}</tbody></table></div> : <p className="empty-state">No students enrolled in this course.</p>}
        </section>
        <section className="panel enroll-panel"><p className="eyebrow">COURSE ROSTER</p><h2>Enroll a student</h2>
          <form className="form-stack" onSubmit={enroll}><label className="field">Search active students<input type="search" value={studentQuery} onChange={(event) => setStudentQuery(event.target.value)} placeholder="Name, roll number or email" /></label><label className="field">Active student<select value={studentId} onChange={(event) => setStudentId(event.target.value)} required><option value="">Choose a student</option>{students.map((student) => <option key={student.id} value={student.id}>{student.roll_number} — {student.first_name} {student.last_name}</option>)}</select></label>
            {students.length === 0 && <p className="muted">All active students are already enrolled.</p>}
            {error && <p className="error-banner" role="alert">{error}</p>}
            <button className="button button--primary" disabled={busy || students.length === 0}>{busy ? "Enrolling…" : "Enroll student"}</button>
          </form>
        </section>
      </div>
    </>
  );
}
