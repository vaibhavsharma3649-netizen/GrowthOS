import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { MotionConfig } from "motion/react";
import { useAuth } from "../auth";
import BrandLogo from "../components/BrandLogo";
import { AIChangingSection } from "../components/landing/AIChangingSection";
import { AdventureSection } from "../components/landing/AdventureSection";
import { CookieConsent } from "../components/landing/CookieConsent";
import { GenAIFeatureSection } from "../components/landing/GenAIFeatureSection";
import { HeroSection } from "../components/landing/HeroSection";
import { Navbar } from "../components/landing/Navbar";
import { SectionTransition } from "../components/landing/SectionTransition";
import { postLoginPath } from "../setup";
import "../landing.css";

export default function Login() {
  const { login, token } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("demo@svc.local");
  const [password, setPassword] = useState("demo1234");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [authOpen, setAuthOpen] = useState(false);

  useEffect(() => {
    if (token) navigate(postLoginPath(), { replace: true });
  }, [token, navigate]);

  useEffect(() => {
    if (!authOpen) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setAuthOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [authOpen]);

  function openAuth(prefillDemo = false) {
    if (prefillDemo) {
      setEmail("demo@svc.local");
      setPassword("demo1234");
    }
    setError("");
    setAuthOpen(true);
  }

  function scrollTo(id: string) {
    if (id === "top") {
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await login(email, password);
      navigate(postLoginPath(), { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <MotionConfig reducedMotion="user">
      <div className="svc-landing">
        <Navbar onOpenAuth={openAuth} onScrollTo={scrollTo} />

        <main>
          <HeroSection
            onEnterWorkspace={() => openAuth(false)}
            onTryDemo={() => openAuth(true)}
          />

          <SectionTransition>
            <AdventureSection onOpenAuth={openAuth} />
            <AIChangingSection />
          </SectionTransition>

          <GenAIFeatureSection />
        </main>

        <footer className="lp-footer">
          <div className="lp-container lp-footer-inner">
            <span>SVC Growth OS · Human + AI Growth Operating System</span>
            <div style={{ display: "flex", gap: 16 }}>
              <button type="button" className="lp-nav-link" onClick={() => openAuth(true)}>
                Demo Account
              </button>
              <button type="button" className="lp-nav-link" onClick={() => openAuth(false)}>
                Sign In
              </button>
            </div>
          </div>
        </footer>

        <CookieConsent onPrivacyClick={() => openAuth(false)} />

        {authOpen && (
          <div
            className="auth-modal-backdrop"
            role="dialog"
            aria-modal="true"
            aria-label="Sign in"
            onClick={(event) => {
              if (event.target === event.currentTarget) setAuthOpen(false);
            }}
          >
            <div className="login-card">
              <button
                type="button"
                className="button ghost small auth-modal-close"
                onClick={() => setAuthOpen(false)}
                aria-label="Close sign in dialog"
              >
                Close
              </button>
              <div className="brand-block login-brand">
                <BrandLogo size={32} />
                <div>
                  <div className="brand-name">Growth OS</div>
                  <div className="brand-sub">Universal AI Growth Platform</div>
                </div>
              </div>
              <h2 style={{ fontSize: 22, color: "var(--text)" }}>Sign in to workspace</h2>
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
        )}
      </div>
    </MotionConfig>
  );
}
