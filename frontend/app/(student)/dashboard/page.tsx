"use client";

import { useEffect, useState } from "react";
import { BookOpen, Flame, Target, Trophy } from "lucide-react";
import { MetricCard } from "@/components/analytics/MetricCard";
import { Card, CardTitle } from "@/components/ui/Card";
import { Progress } from "@/components/ui/Progress";
import { useAuth } from "@/hooks/useAuth";
import { useProgress } from "@/hooks/useProgress";
import { apiGet } from "@/lib/api";

export default function StudentDashboard() {
  const { user } = useAuth();
  const { courseProgress, streak, loading } = useProgress();
  const [recommendations, setRecommendations] = useState<unknown[]>([]);

  useEffect(() => {
    apiGet<{ data: unknown[] }>("/recommendations")
      .then((res) => setRecommendations(res.data || []))
      .catch(() => {});
  }, []);

  if (loading) {
    return (
      <div className="animate-pulse space-y-6">
        <div className="h-8 bg-gray-200 rounded w-64" />
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 bg-gray-200 rounded-card" />
          ))}
        </div>
      </div>
    );
  }

  const enrolledCount = Array.isArray(courseProgress) ? courseProgress.length : 0;
  const completedCount = Array.isArray(courseProgress)
    ? courseProgress.filter((p: any) => p.status === "completed").length
    : 0;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Welcome back, {user?.display_name?.split(" ")[0] || "Learner"}</h1>
        <p className="text-text-muted mt-1">Here is your learning progress</p>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          title="Courses Enrolled"
          value={enrolledCount}
          icon={<BookOpen className="w-8 h-8" />}
        />
        <MetricCard
          title="Completed"
          value={completedCount}
          icon={<Trophy className="w-8 h-8" />}
        />
        <MetricCard
          title="Current Streak"
          value={`${streak.current_streak} days`}
          subtitle={`Longest: ${streak.longest_streak} days`}
          icon={<Flame className="w-8 h-8" />}
        />
        <MetricCard
          title="Recommendations"
          value={recommendations.length}
          icon={<Target className="w-8 h-8" />}
        />
      </div>

      {/* Courses in Progress */}
      <Card>
        <CardTitle>Courses in Progress</CardTitle>
        {enrolledCount === 0 ? (
          <div className="py-8 text-center text-text-muted">
            <BookOpen className="w-10 h-10 mx-auto mb-3 text-brand/30" />
            <p className="text-sm">No courses yet. Browse the catalog to get started.</p>
          </div>
        ) : (
          <div className="space-y-4 mt-4">
            {(courseProgress as any[]).slice(0, 5).map((p: any) => (
              <div key={p.course_id} className="flex items-center gap-4">
                <div className="flex-1">
                  <p className="text-sm font-medium text-text-primary">Course</p>
                  <div className="flex items-center gap-3 mt-1">
                    <Progress value={p.progress_percentage || (p.lessons_completed / Math.max(p.lessons_total, 1)) * 100} className="flex-1" />
                    <span className="text-xs text-text-muted w-10 text-right">
                      {p.lessons_completed}/{p.lessons_total}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
