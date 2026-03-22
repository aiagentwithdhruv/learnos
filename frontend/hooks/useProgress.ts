"use client";

import { useCallback, useEffect, useState } from "react";
import { apiGet } from "@/lib/api";
import type { StreakData } from "@/types";

export function useProgress() {
  const [courseProgress, setCourseProgress] = useState<unknown[]>([]);
  const [streak, setStreak] = useState<StreakData>({ current_streak: 0, longest_streak: 0 });
  const [loading, setLoading] = useState(true);

  const fetchProgress = useCallback(async () => {
    setLoading(true);
    try {
      const [progressRes, streakRes] = await Promise.all([
        apiGet<{ data: unknown[] }>("/progress/courses"),
        apiGet<{ data: StreakData }>("/progress/streaks"),
      ]);
      setCourseProgress(progressRes.data);
      setStreak(streakRes.data);
    } catch {
      // Silently fail — user may not have progress yet
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchProgress();
  }, [fetchProgress]);

  return { courseProgress, streak, loading, refetch: fetchProgress };
}
