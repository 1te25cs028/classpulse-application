import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(params.get("expired") ? "Session expired, please log in again" : "");
  const [busy, setBusy] = useState(false);
  const [apiReady, setApiReady] = useState(false);

  useEffect(() => {
    let active = true;
    api.health()
      .then(() => { if (active) setApiReady(true); })
      .catch(() => { if (active) setApiReady(false); });
    return () => { active = false; };
  }, []);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const user = await login(email, password);
      navigate(user.role === "admin" ? "/dashboard" : "/me", { replace: true });
    } catch (requestError) {
      setError(requestError.response?.status === 401
        ? "Invalid email or password" : getErrorMessage(requestError));
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="login-screen">
      <section className="login-panel">
        <div className="brand brand--login"><span className="brand-mark">C</span><span>Campus<span className="brand-light">Flow</span></span></div>
        <p className="eyebrow">STUDENT MANAGEMENT SYSTEM</p>
        <h1>Welcome back</h1>
        <p className="muted">Sign in to continue to your campus workspace.</p>
        <p className={`connection-status${apiReady ? " is-ready" : ""}`} role="status">
          <span />{apiReady ? "API connected" : "API connection unavailable"}
        </p>
        <form className="form-stack login-form" onSubmit={submit}>
          <label className="field">Email
            <input type="email" autoComplete="username" value={email} onChange={(event) => setEmail(event.target.value)} required maxLength={120} />
          </label>
          <label className="field">Password
            <input type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required />
          </label>
          {error && <p className="error-banner" role="alert">{error}</p>}
          <button className="button button--primary button--wide" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
        </form>
        <p className="login-footnote">For demo accounts, use the credentials in the project README.</p>
      </section>
    </main>
  );
}
