import { useEffect, useState } from "react";
import { api } from "../api";
import { getErrorMessage } from "../api/client";
import { useToast } from "../context/ToastContext";

const today = new Date().toISOString().slice(0, 10);

export default function AttendancePage() {
  const [courses, setCourses] = useState([]);
  const [courseId, setCourseId] = useState("");
  const [date, setDate] = useState(today);
  const [roster, setRoster] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const toast = useToast();

  useEffect(() => {
    api.courses({ page: 1, per_page: 50 }).then(({ data }) => {
      setCourses(data.data);
      if (data.data.length) setCourseId(String(data.data[0].id));
      setLoading(false);
    }).catch((requestError) => { setError(getErrorMessage(requestError)); setLoading(false); });
  }, []);

  useEffect(() => {
    if (!courseId || !date) return undefined;
    let active = true;
    setLoading(true);
    api.attendance(courseId, date).then(({ data }) => {
      if (active) setRoster(data.data.map((item) => ({ ...item, status: item.status || "present" })));
    }).catch((requestError) => { if (active) setError(getErrorMessage(requestError)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [courseId, date]);

  function setAll(status) {
    setRoster((items) => items.map((item) => ({ ...item, status })));
  }
  function setStatus(studentId, status) {
    setRoster((items) => items.map((item) => item.student_id === studentId ? { ...item, status } : item));
  }

  async function save() {
    setSaving(true);
    setError("");
    try {
      const { data } = await api.saveAttendance({
        course_id: Number(courseId), date,
        records: roster.map(({ student_id, status }) => ({ student_id, status })),
      });
      toast(`Attendance saved for ${data.data.saved} students`);
    } catch (requestError) { setError(getErrorMessage(requestError)); }
    finally { setSaving(false); }
  }

  return (
    <>
      <div className="page-heading"><div><p className="eyebrow">CLASSROOM RECORDS</p><h1>Attendance</h1><p className="muted">Mark attendance for an enrolled course roster.</p></div></div>
      <section className="panel">
        <div className="filter-grid filter-grid--attendance">
          <label className="field">Course<select value={courseId} onChange={(event) => setCourseId(event.target.value)}><option value="">Select a course</option>{courses.map((course) => <option key={course.id} value={course.id}>{course.code} — {course.title}</option>)}</select></label>
          <label className="field">Class date<input type="date" value={date} max={today} onChange={(event) => setDate(event.target.value)} /></label>
          <div className="shortcut-actions"><button className="button button--outline" onClick={() => setAll("present")}>Mark all present</button><button className="button button--outline" onClick={() => setAll("absent")}>Mark all absent</button></div>
        </div>
        {error && <p className="error-banner" role="alert">{error}</p>}
        {loading ? <p className="loading-state">Loading class roster…</p> : roster.length === 0 ? <p className="empty-state">No active students are enrolled in this course.</p> : <>
          <div className="table-wrap"><table><caption className="sr-only">Attendance for selected course and date</caption><thead><tr><th scope="col">Roll number</th><th scope="col">Student</th><th scope="col">Attendance status</th></tr></thead><tbody>{roster.map((student) => <tr key={student.student_id}><td>{student.roll_number}</td><td>{student.name}</td><td><div className="attendance-options"><label><input type="radio" name={`status-${student.student_id}`} checked={student.status === "present"} onChange={() => setStatus(student.student_id, "present")} /> Present</label><label><input type="radio" name={`status-${student.student_id}`} checked={student.status === "absent"} onChange={() => setStatus(student.student_id, "absent")} /> Absent</label></div></td></tr>)}</tbody></table></div>
          <div className="form-actions"><button className="button button--primary" disabled={saving} onClick={save}>{saving ? "Saving…" : "Save attendance"}</button></div>
        </>}
      </section>
    </>
  );
}
