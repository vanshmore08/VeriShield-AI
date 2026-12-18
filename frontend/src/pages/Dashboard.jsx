import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import DocumentUpload from "../components/documents/DocumentUpload";
import DocumentList from "../components/documents/DocumentList";

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [refreshKey, setRefreshKey] = useState(0);

  const handleUploaded = () => {
    setRefreshKey((value) => value + 1);
  };

  return (
    <div
      style={{
        padding: "2rem",
        fontFamily: "system-ui, sans-serif",
        maxWidth: "900px",
        margin: "0 auto",
      }}
    >
      <h1>VeriShield AI — Dashboard</h1>

      <p style={{ fontWeight: 600 }}>
        AI ASSISTS. OFFICER DECIDES.
      </p>

      {user && (
        <p>
          Logged in as{" "}
          <strong>{user.full_name}</strong>{" "}
          ({user.role})
        </p>
      )}

      <hr />

      <DocumentUpload onUploaded={handleUploaded} />

      <DocumentList refreshKey={refreshKey} />

      <hr />

      <button onClick={logout}>
        Log Out
      </button>
    </div>
  );
}