"use client";

import { useCallback, useEffect, useState } from "react";
import { apiGet } from "@/lib/api";
import type { Course, PaginatedResponse } from "@/types";

export function useCourses(filters?: { category?: string; difficulty?: string; search?: string }) {
  const [courses, setCourses] = useState<Course[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchCourses = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      if (filters?.category) params.set("category", filters.category);
      if (filters?.difficulty) params.set("difficulty", filters.difficulty);
      if (filters?.search) params.set("search", filters.search);
      const qs = params.toString() ? `?${params.toString()}` : "";
      const res = await apiGet<PaginatedResponse<Course>>(`/courses${qs}`);
      setCourses(res.data);
      setTotal(res.total);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load courses");
    } finally {
      setLoading(false);
    }
  }, [filters?.category, filters?.difficulty, filters?.search]);

  useEffect(() => {
    fetchCourses();
  }, [fetchCourses]);

  return { courses, total, loading, error, refetch: fetchCourses };
}
