import { useEffect, useState } from "react";
import { NavLink, useLocation } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage } from "../api/client";

const views = {
  "/me": ["profile", api.profile],
  "/me/courses": ["courses", api.myCourses],
  "/me/attendance": ["attendance", api.myAttendance],
  "/me/marks": ["marks", api.myMarks],
};

export default function StudentPortalPage() {
  const location = useLocation();
  const path = location.pathname.replace(/\/$/, "") || "/me";
  const [profile, setProfile] = useState(null);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [active, fetchData] = views[path] || views["/me"];

  useEffect(() => {
    let current = true;
    setLoading(true);
    fetchData().then(({ data: result }) => {
      if (current) {
        setData(result.data);
        if (active === "profile") setProfile(result.data);
      }
    }).catch((requestError) => { if (current) setError(getErrorMessage(requestError)); })
      .finally(() => { if (current) setLoading(false); });
    return () => { current = false; };
  }, [path, active, fetchData]);

  const title = active === "profile" ? "My profile" : active === "courses" ? "My courses"
    : active === "attendance" ? "My attendance" : "My marks";
  if (!views[path]) return <section className="panel"><h1>Page not found</h1></section>;
  return (
    <>
      <div className="page-heading"><div><p className="eyebrow">STUDENT PORTAL</p><h1>{title}</h1><p className="muted">Your personal academic information.</p></div></div>
      <nav className="portal-tabs" aria-label="Student information">
        <NavLink end to="/me">Profile</NavLink><NavLink to="/me/courses">Courses</NavLink>
        <NavLink to="/me/attendance">Attendance</NavLink><NavLink to="/me/marks">Marks</NavLink>
      </nav>
      {error && <p className="error-banner" role="alert">{error}</p>}
      {loading ? <p className="loading-state">Loading your information…</p> : active === "profile" && profile ? (
        <section className="panel profile-grid">
          <div><span className="detail-label">Name</span><strong>{profile.first_name} {profile.last_name}</strong></div>
          <div><span className="detail-label">Roll number</span><strong>{profile.roll_number}</strong></div>
          <div><span className="detail-label">Email</span><strong>{profile.email}</strong></div>
          <div><span className="detail-label">Department</span><strong>{profile.department.name}</strong></div>
          <div><span className="detail-label">Semester</span><strong>{profile.semester}</strong></div>
          <div><span className="detail-label">Status</span><span className={`badge badge--${profile.status}`}>{profile.status}</span></div>
        </section>
      ) : active === "courses" ? (
        data?.length ? <div className="portal-card-grid">{data.map((item) => <article className="panel course-card" key={item.enrollment_id}><p className="eyebrow">{item.course.code} · {item.course.credits} CREDITS</p><h2>{item.course.title}</h2><p>{item.course.department.name} · Semester {item.course.semester}</p></article>)}</div> : <p className="empty-state">No courses enrolled yet.</p>
      ) : active === "attendance" ? (
        data?.length ? <div className="panel"><div className="table-wrap"><table><caption className="sr-only">Attendance summary by course</caption><thead><tr><th scope="col">Course</th><th scope="col">Classes held</th><th scope="col">Present</th><th scope="col">Attendance</th></tr></thead><tbody>{data.map((item) => <tr key={item.course.id}><td>{item.course.code} · {item.course.title}</td><td>{item.classes_held}</td><td>{item.present}</td><td>{item.percentage === null ? "No classes yet" : <>{item.percentage}% {item.is_low && <span className="badge badge--low">Low</span>}</>}</td></tr>)}</tbody></table></div></div> : <p className="empty-state">No attendance records yet.</p>
      ) : data?.length ? (
        <div className="panel"><div className="table-wrap"><table><caption className="sr-only">Marks and grades by course</caption><thead><tr><th scope="col">Course</th>{["internal_1", "internal_2", "assignment", "final"].map((item) => <th scope="col" key={item}>{item.replace("_", " ")}</th>)}<th scope="col">Percentage</th><th scope="col">Grade</th></tr></thead><tbody>{data.map((item) => <tr key={item.course.id}><td>{item.course.code} · {item.course.title}</td>{["internal_1", "internal_2", "assignment", "final"].map((exam) => <td key={exam}>{item.marks[exam] ? `${item.marks[exam].obtained}/${item.marks[exam].max}` : "—"}</td>)}<td>{item.percentage === null ? "—" : `${item.percentage}%`}</td><td>{item.grade || "—"}</td></tr>)}</tbody></table></div></div>
      ) : <p className="empty-state">No marks entered yet.</p>}
    </>
  );
}
