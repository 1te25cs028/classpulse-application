import { Link, Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import Layout from "./components/Layout";
import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import StudentsPage from "./pages/StudentsPage";
import StudentFormPage from "./pages/StudentFormPage";
import StudentDetailPage from "./pages/StudentDetailPage";
import CoursesPage from "./pages/CoursesPage";
import CourseFormPage from "./pages/CourseFormPage";
import CourseDetailPage from "./pages/CourseDetailPage";
import AttendancePage from "./pages/AttendancePage";
import MarksPage from "./pages/MarksPage";
import StudentPortalPage from "./pages/StudentPortalPage";

function HomeRedirect() {
  const { user } = useAuth();
  return <Navigate to={user?.role === "admin" ? "/dashboard" : "/me"} replace />;
}

function Protected({ role, children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="screen-center">Restoring your session…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (role && user.role !== role) return <Navigate to={user.role === "admin" ? "/dashboard" : "/me"} replace />;
  return <Layout>{children}</Layout>;
}

const admin = (page) => <Protected role="admin">{page}</Protected>;
const student = (page) => <Protected role="student">{page}</Protected>;

export default function App() {
  const { user } = useAuth();
  return (
    <Routes>
      <Route path="/login" element={user ? <HomeRedirect /> : <LoginPage />} />
      <Route path="/" element={<HomeRedirect />} />
      <Route path="/dashboard" element={admin(<DashboardPage />)} />
      <Route path="/students" element={admin(<StudentsPage />)} />
      <Route path="/students/new" element={admin(<StudentFormPage />)} />
      <Route path="/students/:id/edit" element={admin(<StudentFormPage />)} />
      <Route path="/students/:id" element={admin(<StudentDetailPage />)} />
      <Route path="/courses" element={admin(<CoursesPage />)} />
      <Route path="/courses/new" element={admin(<CourseFormPage />)} />
      <Route path="/courses/:id/edit" element={admin(<CourseFormPage />)} />
      <Route path="/courses/:id" element={admin(<CourseDetailPage />)} />
      <Route path="/attendance" element={admin(<AttendancePage />)} />
      <Route path="/marks" element={admin(<MarksPage />)} />
      <Route path="/me/*" element={student(<StudentPortalPage />)} />
      <Route path="*" element={<main className="page"><h1>Page not found</h1><Link to="/">Go home</Link></main>} />
    </Routes>
  );
}
