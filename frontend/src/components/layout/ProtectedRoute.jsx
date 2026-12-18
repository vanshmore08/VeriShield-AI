import { Navigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

export default function ProtectedRoute({
  children,
  requiredRole,
}) {
  const { token, user, loading } = useAuth();

  if (loading) {
    return (
      <p style={{ padding: "2rem" }}>
        Loading...
      </p>
    );
  }

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  if (
    requiredRole &&
    user?.role !== requiredRole
  ) {
    if (user?.role === "admin") {
      return <Navigate to="/admin" replace />;
    }

    if (user?.role === "officer") {
      return <Navigate to="/officer" replace />;
    }

    return <Navigate to="/login" replace />;
  }

  return children;
}