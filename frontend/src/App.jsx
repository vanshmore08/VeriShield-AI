import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/layout/ProtectedRoute";

import Login from "./pages/Login";
import OfficerDashboardPage from "./pages/OfficerDashboardPage";
import AdminDashboardPage from "./pages/AdminDashboardPage";

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>

          {/* =========================
              LOGIN
          ========================= */}
          <Route
            path="/login"
            element={<Login />}
          />

          {/* =========================
              OFFICER DASHBOARD
          ========================= */}
          <Route
            path="/officer"
            element={
              <ProtectedRoute requiredRole="officer">
                <OfficerDashboardPage />
              </ProtectedRoute>
            }
          />

          {/* =========================
              ADMIN DASHBOARD
          ========================= */}
          <Route
            path="/admin"
            element={
              <ProtectedRoute requiredRole="admin">
                <AdminDashboardPage />
              </ProtectedRoute>
            }
          />

          {/* =========================
              OLD DASHBOARD
              Redirect it to login
          ========================= */}
          <Route
            path="/dashboard"
            element={
              <Navigate
                to="/login"
                replace
              />
            }
          />

          {/* =========================
              DEFAULT
          ========================= */}
          <Route
            path="*"
            element={
              <Navigate
                to="/login"
                replace
              />
            }
          />

        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;