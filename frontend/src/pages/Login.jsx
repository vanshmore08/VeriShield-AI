import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");

    if (!username.trim() || !password) {
      setError("Please enter your username and password.");
      return;
    }

    setLoading(true);

    try {
      const loggedInUser = await login(
        username.trim(),
        password
      );

      if (loggedInUser?.role === "officer") {
        navigate("/officer", {
          replace: true,
        });
        return;
      }

      if (loggedInUser?.role === "admin") {
        navigate("/admin", {
          replace: true,
        });
        return;
      }

      setError("Unauthorized user role.");
    } catch (err) {
      console.error("Login error:", err);

      setError(
        err?.response?.data?.detail ||
          "Invalid username or password."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">

      {/* ======================================================
          BACKGROUND EFFECT
      ====================================================== */}

      <div className="login-background-glow login-glow-one" />
      <div className="login-background-glow login-glow-two" />

      {/* ======================================================
          LOGIN CARD
      ====================================================== */}

      <div className="login-card">

        {/* ====================================================
            BRANDING
        ==================================================== */}

        <div className="login-brand">

          <div className="login-brand-icon">
            <span>✓</span>
          </div>

          <div>
            <h1>VeriShield AI</h1>

            <p>
              AI-Assisted Document Screening
            </p>
          </div>

        </div>

        {/* ====================================================
            RESPONSIBLE AI BADGE
        ==================================================== */}

        <div className="login-ai-badge">
          <span className="login-ai-dot" />
          AI ASSISTS • OFFICER DECIDES
        </div>

        {/* ====================================================
            LOGIN HEADING
        ==================================================== */}

        <div className="login-heading">

          <h2>Welcome back</h2>

          <p>
            Sign in to access the secure screening
            dashboard.
          </p>

        </div>

        {/* ====================================================
            ERROR
        ==================================================== */}

        {error && (
          <div className="login-error">
            <span className="login-error-icon">
              !
            </span>

            <span>{error}</span>
          </div>
        )}

        {/* ====================================================
            FORM
        ==================================================== */}

        <form
          className="login-form"
          onSubmit={handleSubmit}
        >

          {/* USERNAME */}

          <div className="login-field">

            <label htmlFor="username">
              Username
            </label>

            <div className="login-input-wrapper">

              <span className="login-input-icon">
                ◉
              </span>

              <input
                id="username"
                type="text"
                value={username}
                onChange={(event) =>
                  setUsername(event.target.value)
                }
                placeholder="Enter your username"
                autoComplete="username"
                disabled={loading}
              />

            </div>

          </div>

          {/* PASSWORD */}

          <div className="login-field">

            <label htmlFor="password">
              Password
            </label>

            <div className="login-input-wrapper">

              <span className="login-input-icon">
                ◆
              </span>

              <input
                id="password"
                type={
                  showPassword
                    ? "text"
                    : "password"
                }
                value={password}
                onChange={(event) =>
                  setPassword(event.target.value)
                }
                placeholder="Enter your password"
                autoComplete="current-password"
                disabled={loading}
              />

              <button
                type="button"
                className="password-toggle"
                onClick={() =>
                  setShowPassword(
                    (value) => !value
                  )
                }
                disabled={loading}
                aria-label={
                  showPassword
                    ? "Hide password"
                    : "Show password"
                }
              >
                {showPassword
                  ? "Hide"
                  : "Show"}
              </button>

            </div>

          </div>

          {/* LOGIN BUTTON */}

          <button
            type="submit"
            className="login-submit-button"
            disabled={loading}
          >

            {loading ? (
              <>
                <span className="login-spinner" />
                Signing in...
              </>
            ) : (
              <>
                Sign In
                <span className="login-arrow">
                  →
                </span>
              </>
            )}

          </button>

        </form>

        {/* ====================================================
            SECURITY NOTE
        ==================================================== */}

        <div className="login-security-note">

          <div className="login-security-icon">
            ✓
          </div>

          <div>
            <strong>
              Secure Authorized Access
            </strong>

            <p>
              Access is protected using authenticated
              role-based permissions.
            </p>
          </div>

        </div>

        {/* ====================================================
            FOOTER
        ==================================================== */}

        <div className="login-footer">

          <span>
            VeriShield AI
          </span>

          <span className="login-footer-dot">
            •
          </span>

          <span>
            Responsible AI Screening
          </span>

        </div>

      </div>

    </div>
  );
}

export default Login;