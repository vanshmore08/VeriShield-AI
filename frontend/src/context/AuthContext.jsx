import {
  createContext,
  useContext,
  useState,
  useEffect,
} from "react";

import api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(
    localStorage.getItem("vs_token")
  );

  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // ============================================================
  // LOAD CURRENT USER WHEN TOKEN EXISTS
  // ============================================================
  useEffect(() => {
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }

    setLoading(true);

    api
      .get("/api/auth/me")
      .then((res) => {
        setUser(res.data);
      })
      .catch((error) => {
        console.error("Auth restore error:", error);

        localStorage.removeItem("vs_token");
        setToken(null);
        setUser(null);
      })
      .finally(() => {
        setLoading(false);
      });
  }, [token]);

  // ============================================================
  // LOGIN
  // ============================================================
  const login = async (username, password) => {
    const res = await api.post("/api/auth/login", {
      username,
      password,
    });

    const accessToken = res.data.access_token;

    // Save token
    localStorage.setItem("vs_token", accessToken);

    // Update token state
    setToken(accessToken);

    // Immediately fetch logged-in user
    const meResponse = await api.get("/api/auth/me", {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    });

    setUser(meResponse.data);

    return meResponse.data;
  };

  // ============================================================
  // LOGOUT
  // ============================================================
  const logout = () => {
    localStorage.removeItem("vs_token");

    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        token,
        user,
        login,
        logout,
        loading,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);