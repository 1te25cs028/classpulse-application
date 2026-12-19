import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage } from "../api/client";
import { useToast } from "../context/ToastContext";

export default function CoursesPage() {
  const [courses, setCourses] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [query, setQuery] = useState("");
  const [department, setDepartment] = useState("");
  const [semester, setSemester] = useState("");
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState({ pages: 0, total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const toast = useToast();

  useEffect(() => {
    api.departments().then(({ data }) => setDepartments(data.data))
      .catch((requestError) => setError(getErrorMessage(requestError)));
  }, []);
  useEffect(() => {
    const timer = setTimeout(() => setPage(1), 300);
    return () => clearTimeout(timer);
  }, [query]);
  useEffect(() => {
    let active = true;
    setLoading(true);
    api.courses({ q: query || undefined, department_id: department || undefined,
      semester: semester || undefined, page, per_page: 10 })
      .then(({ data }) => { if (active) { setCourses(data.data); setMeta(data.meta); setError(""); } })
      .catch((requestError) => { if (active) setError(getErrorMessage(requestError)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [query, department, semester, page]);

  async function remove(course) {
    if (!window.confirm(`Delete ${course.code} — ${course.title}? This cannot be undone.`)) return;
    try {
      await api.deleteCourse(course.id);
      setCourses((items) => items.filter((item) => item.id !== course.id));
      toast("Course deleted");
    } catch (requestError) {
      toast(getErrorMessage(requestError), "error");
    }
  }

  return (
    <>
      <div className="page-heading"><div><p className="eyebrow">ACADEMIC CATALOG</p><h1>Courses</h1><p className="muted">Manage the curriculum and student enrollments.</p></div><Link className="button button--primary" to="/courses/new">＋ Add course</Link></div>
      <section className="panel">
        <div className="filter-grid filter-grid--courses">
          <label className="field field--search">Search courses<input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Course code or title" /></label>
          <label className="field">Department<select value={department} onChange={(event) => { setDepartment(event.target.value); setPage(1); }}><option value="">All departments</option>{departments.map((item) => <option key={item.id} value={item.id}>{item.code}</option>)}</select></label>
          <label className="field">Semester<select value={semester} onChange={(event) => { setSemester(event.target.value); setPage(1); }}><option value="">All semesters</option>{Array.from({ length: 8 }, (_, index) => <option key={index + 1}>{index + 1}</option>)}</select></label>
        </div>
        {error && <div className="error-banner" role="alert">{error}</div>}
        {loading ? <p className="loading-state">Loading courses…</p> : courses.length === 0 ? <p className="empty-state">No courses match your search.</p> : <>
          <div className="table-wrap"><table><caption className="sr-only">Courses</caption><thead><tr><th scope="col">Course</th><th scope="col">Department</th><th scope="col">Semester</th><th scope="col">Credits</th><th scope="col">Students</th><th scope="col">Actions</th></tr></thead>
            <tbody>{courses.map((course) => <tr key={course.id}><td><Link className="student-name" to={`/courses/${course.id}`}>{course.code}</Link><span className="table-subtext">{course.title}</span></td><td>{course.department.code}</td><td>{course.semester}</td><td>{course.credits}</td><td>{course.enrollment_count}</td><td><div className="table-actions"><Link to={`/courses/${course.id}/edit`}>Edit</Link><button className="text-button text-button--danger" onClick={() => remove(course)}>Delete</button></div></td></tr>)}</tbody>
          </table></div>
          <div className="pagination"><span>{meta.total} courses · Page {page} of {meta.pages}</span><div><button className="button button--outline" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button><button className="button button--outline" disabled={page >= meta.pages} onClick={() => setPage(page + 1)}>Next</button></div></div>
        </>}
      </section>
    </>
  );
}
