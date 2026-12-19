import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage } from "../api/client";
import { useToast } from "../context/ToastContext";

export default function StudentsPage() {
  const [students, setStudents] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [meta, setMeta] = useState({ page: 1, pages: 0, total: 0 });
  const [query, setQuery] = useState("");
  const [search, setSearch] = useState("");
  const [department, setDepartment] = useState("");
  const [semester, setSemester] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const toast = useToast();

  useEffect(() => {
    const timeout = window.setTimeout(() => {
      setSearch(query);
      setPage(1);
    }, 300);
    return () => window.clearTimeout(timeout);
  }, [query]);

  useEffect(() => {
    api.departments().then(({ data }) => setDepartments(data.data))
      .catch((requestError) => setError(getErrorMessage(requestError)));
  }, []);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    api.students({
      q: search || undefined, department_id: department || undefined,
      semester: semester || undefined, status: status || undefined,
      page, per_page: 10,
    }).then(({ data }) => {
      if (active) { setStudents(data.data); setMeta(data.meta); }
    }).catch((requestError) => {
      if (active) setError(getErrorMessage(requestError));
    }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [search, department, semester, status, page]);

  async function toggleStatus(student) {
    const action = student.status === "active" ? "deactivate" : "reactivate";
    const pronoun = student.gender === "female" ? "She" : student.gender === "male" ? "He" : "They";
    if (student.status === "active" && !window.confirm(
      `Deactivate ${student.first_name} ${student.last_name}? ${pronoun} will no longer be able to log in.`
    )) return;
    try {
      if (action === "deactivate") await api.deactivateStudent(student.id);
      else await api.reactivateStudent(student.id);
      toast(`Student ${action}d`);
      setStudents((current) => current.map((item) => item.id === student.id
        ? { ...item, status: action === "deactivate" ? "inactive" : "active" } : item));
    } catch (requestError) {
      toast(getErrorMessage(requestError), "error");
    }
  }

  function clearFilters() {
    setQuery(""); setSearch(""); setDepartment(""); setSemester(""); setStatus(""); setPage(1);
  }

  return (
    <>
      <div className="page-heading"><div><p className="eyebrow">PEOPLE DIRECTORY</p><h1>Students</h1><p className="muted">Manage student records, enrollment status and profiles.</p></div><Link className="button button--primary" to="/students/new">＋ Add student</Link></div>
      <section className="panel">
        <div className="filter-grid">
          <label className="field field--search">Search students<input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Name, roll number or email" /></label>
          <label className="field">Department<select value={department} onChange={(event) => { setDepartment(event.target.value); setPage(1); }}><option value="">All departments</option>{departments.map((dept) => <option key={dept.id} value={dept.id}>{dept.code}</option>)}</select></label>
          <label className="field">Semester<select value={semester} onChange={(event) => { setSemester(event.target.value); setPage(1); }}><option value="">All semesters</option>{Array.from({ length: 8 }, (_, index) => <option key={index + 1}>{index + 1}</option>)}</select></label>
          <label className="field">Status<select value={status} onChange={(event) => { setStatus(event.target.value); setPage(1); }}><option value="">All statuses</option><option value="active">Active</option><option value="inactive">Inactive</option></select></label>
          <button className="button button--quiet clear-button" onClick={clearFilters}>Clear filters</button>
        </div>
        {error && <div className="error-banner" role="alert">{error}</div>}
        {loading ? <p className="loading-state">Loading students…</p> : students.length === 0 ? (
          <div className="empty-state"><strong>No students match your search</strong><span>Try changing your search or filters.</span></div>
        ) : (
          <>
            <div className="table-wrap"><table><caption className="sr-only">Student records</caption>
              <thead><tr><th scope="col">Student</th><th scope="col">Roll number</th><th scope="col">Department</th><th scope="col">Semester</th><th scope="col">Status</th><th scope="col">Actions</th></tr></thead>
              <tbody>{students.map((student) => <tr key={student.id}>
                <td><Link className="student-name" to={`/students/${student.id}`}>{student.first_name} {student.last_name}</Link><span className="table-subtext">{student.email}</span></td>
                <td>{student.roll_number}</td><td>{student.department.code}</td><td>{student.semester}</td>
                <td><span className={`badge badge--${student.status}`}>{student.status}</span></td>
                <td><div className="table-actions"><Link to={`/students/${student.id}/edit`}>Edit</Link><button className="text-button" onClick={() => toggleStatus(student)}>{student.status === "active" ? "Deactivate" : "Reactivate"}</button></div></td>
              </tr>)}</tbody>
            </table></div>
            <div className="pagination"><span>{meta.total} students · Page {meta.page} of {meta.pages}</span><div><button className="button button--outline" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button><button className="button button--outline" disabled={page >= meta.pages} onClick={() => setPage(page + 1)}>Next</button></div></div>
          </>
        )}
      </section>
    </>
  );
}
