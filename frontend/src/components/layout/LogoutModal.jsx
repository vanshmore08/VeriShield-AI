import { useEffect } from "react";

function LogoutModal({ user, onCancel, onConfirm }) {
  useEffect(() => {
    const handleKeyDown = (event) => {
      if (event.key === "Escape") {
        onCancel();
      }
    };

    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [onCancel]);

  const isAdmin = user?.role === "admin";

  return (
    <div
      className="logout-modal-overlay"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) {
          onCancel();
        }
      }}
    >
      <div
        className="logout-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="logout-modal-title"
      >
        <div className="logout-modal-icon">
          ↪
        </div>

        <div className="logout-modal-content">
          <h2 id="logout-modal-title">
            Sign out of VeriShield AI?
          </h2>

          <p>
            You are currently signed in as
          </p>

          <div className="logout-user-card">
            <div className="logout-user-avatar">
              {user?.full_name?.charAt(0)?.toUpperCase() || "U"}
            </div>

            <div>
              <strong>
                {user?.full_name || "Authorized User"}
              </strong>

              <span>
                {isAdmin
                  ? "Administrator Account"
                  : "Officer Account"}
              </span>
            </div>
          </div>

          <p className="logout-modal-note">
            Your current session will be securely ended.
            You will need to sign in again to access your dashboard.
          </p>
        </div>

        <div className="logout-modal-actions">
          <button
            type="button"
            className="logout-cancel-button"
            onClick={onCancel}
          >
            Cancel
          </button>

          <button
            type="button"
            className="logout-confirm-button"
            onClick={onConfirm}
          >
            <span>↪</span>
            Sign Out
          </button>
        </div>
      </div>
    </div>
  );
}

export default LogoutModal;