import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage } from "../api/client";

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.dashboard().then(({ data }) => setStats(data.data))
      .catch((requestError) => setError(getErrorMessage(requestError)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="loading-state">Loading your overview…</p>;
  if (error) return <div className="error-banner" role="alert">{error}<button onClick={() => window.location.reload()}>Retry</button></div>;
  const cards = [
    ["Active students", stats.total_students, "Enrolled learners"],
    ["Courses", stats.total_courses, "Available classes"],
    ["Enrollments", stats.total_enrollments, "Course registrations"],
    ["Departments", stats.total_departments, "Academic units"],
  ];

  return (
    <>
      <div className="page-heading">
        <div><p className="eyebrow">CAMPUS AT A GLANCE</p><h1>Good day, Admin</h1><p className="muted">Here’s what’s happening across your campus.</p></div>
        <Link className="button button--primary" to="/students/new">＋ Add student</Link>
      </div>
      <section className="stat-grid" aria-label="Campus statistics">
        {cards.map(([label, value, note], index) => (
          <article className="stat-card" key={label}>
            <span className={`stat-icon stat-icon--${index}`}>{["S", "C", "E", "D"][index]}</span>
            <p>{label}</p><strong>{value}</strong><small>{note}</small>
          </article>
        ))}
      </section>
      <div className="dashboard-grid">
        <section className="panel">
          <div className="section-heading"><div><p className="eyebrow">LATEST RECORDS</p><h2>Recently added students</h2></div><Link to="/students">View all</Link></div>
          {stats.recent_students.length ? (
            <div className="table-wrap"><table><caption className="sr-only">Recently added students</caption>
              <thead><tr><th scope="col">Student</th><th scope="col">Roll number</th><th scope="col">Department</th></tr></thead>
              <tbody>{stats.recent_students.map((student) => (
                <tr key={student.id}><td><Link to={`/students/${student.id}`}>{student.name}</Link></td><td>{student.roll_number}</td><td>{student.department_code}</td></tr>
              ))}</tbody>
            </table></div>
          ) : <p className="empty-state">No students have been added yet.</p>}
        </section>
        <section className="panel department-panel">
          <div className="section-heading"><div><p className="eyebrow">COMMUNITY</p><h2>By department</h2></div></div>
          {stats.students_by_department.map((item) => {
            const width = stats.total_students ? `${item.count / stats.total_students * 100}%` : "0%";
            return <div className="bar-row" key={item.code}>
              <div><strong>{item.code}</strong><span>{item.count}</span></div>
              <div className="bar-track"><span style={{ width }} /></div>
            </div>;
          })}
        </section>
      </div>
    </>
  );
}
