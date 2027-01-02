import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { login } from "../../services/users";
import { saveTokens } from "../../services/authStorage";
import "./auth.css";

export function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [remember, setRemember] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError("");
    try { const tokens = await login(email, password); saveTokens(tokens); if (!remember) sessionStorage.setItem("session_login", "1"); const payload = JSON.parse(atob(tokens.access.split(".")[1])) as { role?: string }; const home = payload.role === "STUDENT" ? "/student" : payload.role === "INSTRUCTOR" ? "/instructor" : "/admin"; navigate(home, { replace: true }); }
    catch (e) { setError(e instanceof Error ? e.message : "Unable to sign in."); }
    finally { setBusy(false); }
  }
  return <main className="auth-page"><header className="auth-brand">EXAMFLOW<span>ONLINE EXAMINATION SYSTEM</span></header><h1>Welcome Back</h1><p className="auth-intro">Sign in to access your account.</p><form className="auth-card" onSubmit={submit}><h2>ACCOUNT INFORMATION</h2><label>Email Address *<input required type="email" autoComplete="email" placeholder="Enter your email address" value={email} onChange={e => setEmail(e.target.value)} /></label><label>Password *<span className="auth-password"><input required type={showPassword ? "text" : "password"} autoComplete="current-password" placeholder="Enter your password" value={password} onChange={e => setPassword(e.target.value)} /><button type="button" onClick={() => setShowPassword(v => !v)} aria-label="Toggle password visibility">{showPassword ? "Hide" : "Show"}</button></span></label><div className="auth-options"><label className="auth-check"><input type="checkbox" checked={remember} onChange={e => setRemember(e.target.checked)} /> Remember me</label><Link to="/forgot-password">Forgot password?</Link></div>{error && <p className="auth-error">{error}</p>}<button className="auth-submit" disabled={busy}>{busy ? "SIGNING IN…" : "SIGN IN"}</button></form><footer>© 2026 ExamFlow</footer></main>;
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  return <main className="auth-page"><header className="auth-brand">EXAMFLOW</header><h1>Forgot Password?</h1><p className="auth-intro">Enter your registered email to request a reset.</p><form className="auth-card" onSubmit={e => { e.preventDefault(); setSent(true); }}><h2>ACCOUNT RECOVERY</h2><label>Registered Email Address *<input required type="email" placeholder="Enter your email address" value={email} onChange={e => setEmail(e.target.value)} /></label><button className="auth-submit">SEND RESET INSTRUCTIONS</button>{sent && <p className="auth-error">Password reset is not available yet. The authentication service has no reset request endpoint.</p>}<Link className="auth-back" to="/login">Back to Login</Link></form></main>;
}
