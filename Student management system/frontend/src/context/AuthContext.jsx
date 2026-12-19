import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { api } from "../api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(localStorage.getItem("sms_token")));

  useEffect(() => {
    if (!localStorage.getItem("sms_token")) return;
    api.me()
      .then(({ data }) => setUser(data.data))
      .catch(() => {
        localStorage.removeItem("sms_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const value = useMemo(() => ({
    user,
    loading,
    async login(email, password) {
      const { data } = await api.login({ email, password });
      localStorage.setItem("sms_token", data.data.access_token);
      setUser(data.data.user);
      return data.data.user;
    },
    logout() {
      localStorage.removeItem("sms_token");
      setUser(null);
    },
  }), [user, loading]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
