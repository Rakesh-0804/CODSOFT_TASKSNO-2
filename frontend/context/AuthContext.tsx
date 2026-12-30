"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiFetch, clearAuth, getStoredAuth, saveAuth, User } from "@/services/api";

interface AuthContextValue {
  user: User | null;
  token: string | null;
  loading: boolean;
  loginWithToken: (token: string, user: User) => void;
  loginDemoUser: () => Promise<User>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue>({
  user: null,
  token: null,
  loading: true,
  loginWithToken: () => {},
  loginDemoUser: async () => {
    throw new Error("AuthProvider missing");
  },
  logout: () => {},
  refreshUser: async () => {},
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    const stored = getStoredAuth();
    if (!stored?.token) {
      setUser(null);
      setToken(null);
      setLoading(false);
      return;
    }
    try {
      const fresh = await apiFetch<User>("/auth/me");
      saveAuth(stored.token, fresh);
      setToken(stored.token);
      setUser(fresh);
    } catch {
      clearAuth();
      setUser(null);
      setToken(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const loginWithToken = useCallback((newToken: string, newUser: User) => {
    saveAuth(newToken, newUser);
    setToken(newToken);
    setUser(newUser);
  }, []);

  const loginDemoUser = useCallback(async () => {
    const res = await apiFetch<{ access_token: string; user: User }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: "ananya@foodwise.ai",
        password: "foodwise123",
      }),
    });
    saveAuth(res.access_token, res.user);
    setToken(res.access_token);
    setUser(res.user);
    return res.user;
  }, []);

  const logout = useCallback(() => {
    clearAuth();
    setToken(null);
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider
      value={{ user, token, loading, loginWithToken, loginDemoUser, logout, refreshUser }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
