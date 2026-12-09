import { createContext, useContext, useEffect, useState } from 'react';
import {
  clearAuthStorage,
  getStoredToken,
  getStoredUser,
  setAuthStorage,
  updateStoredUser,
} from '../services/api';
import { fetchCurrentUser, loginUser, registerUser } from '../services/authService';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getStoredUser());
  const [token, setToken] = useState(() => getStoredToken());
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    async function verifySession() {
      const existingToken = getStoredToken();
      if (!existingToken) {
        if (active) setLoading(false);
        return;
      }
      try {
        const freshUser = await fetchCurrentUser();
        if (active) {
          setUser(freshUser);
          updateStoredUser(freshUser);
        }
      } catch {
        clearAuthStorage();
        if (active) {
          setUser(null);
          setToken(null);
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    verifySession();
    return () => {
      active = false;
    };
  }, []);

  async function login(email, password, rememberMe = false) {
    const data = await loginUser({ email, password });
    setAuthStorage(data.access_token, data.user, rememberMe);
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  }

  async function register(payload) {
    const data = await registerUser(payload);
    setAuthStorage(data.access_token, data.user, false);
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  }

  function refreshUser(updatedUser) {
    setUser(updatedUser);
    updateStoredUser(updatedUser);
  }

  function logout() {
    clearAuthStorage();
    setToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        isAuthenticated: Boolean(token && user),
        login,
        register,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used inside an AuthProvider.');
  }
  return ctx;
}
