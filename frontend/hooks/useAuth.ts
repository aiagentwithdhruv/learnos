"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { apiGet, apiPost } from "@/lib/api";
import type { User } from "@/types";

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      setLoading(false);
      return;
    }

    apiGet<{ data: User }>("/auth/me")
      .then((res) => setUser(res.data))
      .catch(() => {
        localStorage.removeItem("access_token");
        localStorage.removeItem("organization_id");
      })
      .finally(() => setLoading(false));
  }, []);

  const login = useCallback(
    async (email: string, password: string) => {
      const res = await apiPost<{ data: { access_token: string; refresh_token: string; user: User } }>(
        "/auth/login",
        { email, password }
      );
      localStorage.setItem("access_token", res.data.access_token);
      localStorage.setItem("organization_id", res.data.user.organization_id);
      setUser(res.data.user);

      const role = res.data.user.role;
      if (role === "admin") router.push("/admin/dashboard");
      else if (role === "instructor") router.push("/instructor/dashboard");
      else router.push("/dashboard");
    },
    [router]
  );

  const signup = useCallback(
    async (email: string, password: string, displayName: string, role: string) => {
      const res = await apiPost<{ data: { access_token: string; user: User } }>("/auth/signup", {
        email,
        password,
        display_name: displayName,
        role,
      });
      localStorage.setItem("access_token", res.data.access_token);
      localStorage.setItem("organization_id", res.data.user.organization_id);
      setUser(res.data.user);
      router.push("/dashboard");
    },
    [router]
  );

  const logout = useCallback(() => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("organization_id");
    setUser(null);
    router.push("/login");
  }, [router]);

  return { user, loading, login, signup, logout };
}
