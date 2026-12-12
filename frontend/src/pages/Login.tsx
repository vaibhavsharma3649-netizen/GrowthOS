import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

export default function Login() {
  const { login, token } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("demo@svc.local");
  const [password, setPassword] = useState("demo1234");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (token) navigate("/", { replace: true });
  }, [token, navigate]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await login(email, password);
      navigate("/", { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-screen">
      <div className="login-glow" />
      <div className="login-card">
        <div className="brand-block login-brand">
          <div className="brand-mark">SVC</div>
          <div>
            <div className="brand-name">Growth OS</div>
            <div className="brand-sub">Universal AI Growth Platform</div>
          </div>
        </div>
        <h1>Sign in</h1>
        <p className="muted">
          Research a business, build a campaign, score leads, and ask your specialist agents.
        </p>
        <form onSubmit={submit} className="form">
          <label className="field">
            <span>Email</span>
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              autoComplete="username"
              required
            />
          </label>
          <label className="field">
            <span>Password</span>
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete="current-password"
              required
            />
          </label>
          {error && <div className="error-box">{error}</div>}
          <button className="button primary full" type="submit" disabled={busy}>
            {busy ? "Signing in…" : "Sign in"}
          </button>
        </form>
        <button
          className="button ghost full"
          type="button"
          onClick={() => {
            setEmail("demo@svc.local");
            setPassword("demo1234");
          }}
        >
          Use demo account
        </button>
        <div className="demo-hint">
          <span className="muted small">Demo credentials</span>
          <code>demo@svc.local / demo1234</code>
        </div>
      </div>
    </div>
  );
}
