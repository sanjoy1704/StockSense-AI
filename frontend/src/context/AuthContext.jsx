import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext();

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem('stocksense_token') || null);
  const [isLoading, setIsLoading] = useState(true);

  // Configure axios authorization header when token changes
  useEffect(() => {
    if (token) {
      localStorage.setItem('stocksense_token', token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      // Fetch user profile
      axios
        .get(`${API_BASE_URL}/auth/me`, {
          headers: { Authorization: `Bearer ${token}` },
        })
        .then((res) => setUser(res.data))
        .catch((err) => {
          const status = err?.response?.status;
          if (status === 401 || status === 403) {
            logout();
          }
        })
        .finally(() => setIsLoading(false));
    } else {
      localStorage.removeItem('stocksense_token');
      delete axios.defaults.headers.common['Authorization'];
      setUser(null);
      setIsLoading(false);
    }
  }, [token]);

  const login = async (email, password) => {
    const res = await axios.post(`${API_BASE_URL}/auth/login`, { email, password });
    const { access_token, user: userData } = res.data;
    setToken(access_token);
    setUser(userData);
    return userData;
  };

  const register = async (email, username, password, fullName) => {
    const res = await axios.post(`${API_BASE_URL}/auth/register`, {
      email,
      username,
      password,
      full_name: fullName,
    });
    const { access_token, user: userData } = res.data;
    setToken(access_token);
    setUser(userData);
    return userData;
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('stocksense_token');
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!user,
        isAdmin: Boolean(user?.is_superuser),
        isLoading,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
