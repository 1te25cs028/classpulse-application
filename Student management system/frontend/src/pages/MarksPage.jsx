import { useEffect, useMemo, useState } from "react";
import { api } from "../api";
import { getErrorMessage } from "../api/client";
import { useToast } from "../context/ToastContext";

const exams = [
  ["internal_1", "Internal 1"], ["internal_2", "Internal 2"],
  ["assignment", "Assignment"], ["final", "Final"],
];

export default function MarksPage() {
  const [courses, setCourses] = useState([]);
  const [courseId, setCourseId] = useState("");
  const [exam, setExam] = useState("internal_1");
  const [maxMarks, setMaxMarks] = useState("25");
  const [roster, setRoster] = useState([]);
  const [values, setValues] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const toast = useToast();
  const selectedCourse = useMemo(() => courses.find((item) => String(item.id) === courseId), [courses, courseId]);

  useEffect(() => {
    api.courses({ page: 1, per_page: 50 }).then(({ data }) => {
      setCourses(data.data);
      if (data.data.length) setCourseId(String(data.data[0].id));
      setLoading(false);
    }).catch((requestError) => { setError(getErrorMessage(requestError)); setLoading(false); });
  }, []);

  useEffect(() => {
    if (!courseId) return undefined;
    let active = true;
    setLoading(true);
    api.marks(courseId).then(({ data }) => {
      if (!active) return;
      setRoster(data.data);
      setValues(Object.fromEntries(data.data.map((item) => [
        item.student_id, item.marks[exam]?.obtained ?? "",
      ])));
      const configured = data.data.find((item) => item.marks[exam])?.marks[exam]?.max;
      if (configured) setMaxMarks(String(configured));
    }).catch((requestError) => { if (active) setError(getErrorMessage(requestError)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [courseId]);

  function changeExam(value) {
    setExam(value);
    setValues(Object.fromEntries(roster.map((item) => [
      item.student_id, item.marks[value]?.obtained ?? "",
    ])));
    const configured = roster.find((item) => item.marks[value])?.marks[value]?.max;
    setMaxMarks(configured ? String(configured) : "25");
  }

  async function save() {
    setError("");
    const max = Number(maxMarks);
    if (!Number.isInteger(max) || max < 1 || max > 100) {
      setError("Max marks must be 1-100");
      return;
    }
    const records = roster.map((item) => ({
      student_id: item.student_id,
      obtained_marks: values[item.student_id] === "" ? null : Number(values[item.student_id]),
    }));
    if (records.some((item) => item.obtained_marks === null ||
      !Number.isFinite(item.obtained_marks) || item.obtained_marks < 0 || item.obtained_marks > max)) {
      setError(`Enter marks between 0 and ${max} for every student.`);
      return;
    }
    setSaving(true);
    try {
      const { data } = await api.saveMarks({
        course_id: Number(courseId), exam_type: exam, max_marks: max, records,
      });
      toast(`Marks saved for ${data.data.saved} students`);
      const result = await api.marks(courseId);
      setRoster(result.data.data);
    } catch (requestError) { setError(getErrorMessage(requestError)); }
    finally { setSaving(false); }
  }

  return (
    <>
      <div className="page-heading"><div><p className="eyebrow">ASSESSMENT RECORDS</p><h1>Marks & grades</h1><p className="muted">Enter a course assessment and review computed grades.</p></div></div>
      <section className="panel">
        <div className="filter-grid filter-grid--attendance">
          <label className="field">Course<select value={courseId} onChange={(event) => setCourseId(event.target.value)}><option value="">Select a course</option>{courses.map((course) => <option key={course.id} value={course.id}>{course.code} — {course.title}</option>)}</select></label>
          <label className="field">Assessment<select value={exam} onChange={(event) => changeExam(event.target.value)}>{exams.map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
          <label className="field">Maximum marks<input type="number" min="1" max="100" step="1" value={maxMarks} onChange={(event) => setMaxMarks(event.target.value)} /></label>
        </div>
        {selectedCourse && <p className="muted grade-note">Grades use the published SMS grade scale and are calculated from all entered assessments.</p>}
        {error && <p className="error-banner" role="alert">{error}</p>}
        {loading ? <p className="loading-state">Loading marks roster…</p> : roster.length === 0 ? <p className="empty-state">No active students are enrolled in this course.</p> : <>
          <div className="table-wrap"><table><caption className="sr-only">Marks by student</caption><thead><tr><th scope="col">Roll number</th><th scope="col">Student</th><th scope="col">Obtained / {maxMarks || "max"}</th><th scope="col">Course %</th><th scope="col">Grade</th></tr></thead><tbody>{roster.map((item) => <tr key={item.student_id}><td>{item.roll_number}</td><td>{item.name}</td><td><input className="marks-input" type="number" min="0" max={maxMarks} step="0.5" aria-label={`${item.name} marks`} value={values[item.student_id] ?? ""} onChange={(event) => setValues((current) => ({ ...current, [item.student_id]: event.target.value }))} /></td><td>{item.percentage === null ? "—" : `${item.percentage}%`}</td><td>{item.grade || "—"}</td></tr>)}</tbody></table></div>
          <div className="form-actions"><button className="button button--primary" disabled={saving} onClick={save}>{saving ? "Saving…" : "Save marks"}</button></div>
        </>}
      </section>
    </>
  );
}
