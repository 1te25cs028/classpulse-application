import { useEffect, useRef, useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage, getFieldErrors } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

const adminLinks = [
  ["/dashboard", "Overview"], ["/students", "Students"], ["/courses", "Courses"],
  ["/attendance", "Attendance"], ["/marks", "Marks"],
];
const studentLinks = [
  ["/me", "My profile"], ["/me/courses", "My courses"],
  ["/me/attendance", "Attendance"], ["/me/marks", "Marks"],
];

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const [passwordOpen, setPasswordOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const dialogRef = useRef(null);
  const navigate = useNavigate();
  const toast = useToast();
  const links = user.role === "admin" ? adminLinks : studentLinks;

  useEffect(() => {
    if (!passwordOpen) return undefined;
    const previousFocus = document.activeElement;
    const dialog = dialogRef.current;
    dialog?.querySelector("input")?.focus();
    function trapFocus(event) {
      if (event.key === "Escape") {
        setPasswordOpen(false);
        return;
      }
      if (event.key !== "Tab" || !dialog) return;
      const focusable = [...dialog.querySelectorAll("button, input")].filter((item) => !item.disabled);
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
    document.addEventListener("keydown", trapFocus);
    return () => {
      document.removeEventListener("keydown", trapFocus);
      if (previousFocus instanceof HTMLElement) previousFocus.focus();
    };
  }, [passwordOpen]);

  async function changePassword(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const current_password = form.get("current_password");
    const new_password = form.get("new_password");
    if (new_password.length < 8 || !/[A-Za-z]/.test(new_password) || !/\d/.test(new_password)) {
      setFieldErrors({ new_password: "Password must be 8+ characters with a letter and a number" });
      return;
    }
    setBusy(true);
    setError("");
    setFieldErrors({});
    try {
      await api.changePassword({ current_password, new_password });
      setPasswordOpen(false);
      toast("Password updated");
    } catch (requestError) {
      setError(getErrorMessage(requestError));
      setFieldErrors(getFieldErrors(requestError));
    } finally {
      setBusy(false);
    }
  }

  function signOut() {
    logout();
    navigate("/login", { replace: true });
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">C</span><span>Campus<span className="brand-light">Flow</span></span></div>
        <p className="nav-caption">{user.role === "admin" ? "MANAGEMENT" : "STUDENT SPACE"}</p>
        <nav aria-label="Main navigation">
          {links.map(([href, label]) => (
            <NavLink key={href} to={href} end={href === "/me"} className={({ isActive }) => `nav-link${isActive ? " is-active" : ""}`}>
              <span className="nav-dot" aria-hidden="true" />{label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="avatar">{(user.name || user.email).slice(0, 1).toUpperCase()}</div>
          <div className="user-summary"><strong>{user.name}</strong><span>{user.role}</span></div>
        </div>
      </aside>
      <section className="workspace">
        <header className="topbar">
          <span className="topbar-label">STUDENT MANAGEMENT SYSTEM</span>
          <div className="topbar-actions">
            <button className="button button--quiet" onClick={() => setPasswordOpen(true)}>Change password</button>
            <button className="button button--outline" onClick={signOut}>Log out</button>
          </div>
        </header>
        <main className="page-content">{children}</main>
      </section>
      {passwordOpen && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => {
          if (event.target === event.currentTarget) setPasswordOpen(false);
        }}>
          <section className="modal" ref={dialogRef} role="dialog" aria-modal="true" aria-labelledby="password-title">
            <button className="modal-close" aria-label="Close dialog" onClick={() => setPasswordOpen(false)}>×</button>
            <h2 id="password-title">Change password</h2>
            <form className="form-stack" onSubmit={changePassword}>
              <label>Current password<input name="current_password" type="password" autoComplete="current-password" required /></label>
              {fieldErrors.current_password && <p className="field-error">{fieldErrors.current_password}</p>}
              <label>New password<input name="new_password" type="password" autoComplete="new-password" required /></label>
              {fieldErrors.new_password && <p className="field-error">{fieldErrors.new_password}</p>}
              {error && <p className="error-banner" role="alert">{error}</p>}
              <button className="button button--primary" disabled={busy}>{busy ? "Saving…" : "Update password"}</button>
            </form>
          </section>
        </div>
      )}
    </div>
  );
}
