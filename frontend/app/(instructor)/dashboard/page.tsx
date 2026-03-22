"use client";

import { useEffect, useState } from "react";
import { BookOpen, Users, BarChart3, AlertTriangle } from "lucide-react";
import { MetricCard } from "@/components/analytics/MetricCard";
import { Card, CardTitle } from "@/components/ui/Card";
import { apiGet } from "@/lib/api";

export default function InstructorDashboard() {
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<{ data: any }>("/analytics/dashboard")
      .then((res) => setMetrics(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="animate-pulse space-y-6">
        <div className="h-8 bg-gray-200 rounded w-48" />
        <div className="grid grid-cols-4 gap-4">{[1,2,3,4].map(i => <div key={i} className="h-28 bg-gray-200 rounded-card" />)}</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="page-title">Instructor Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard title="Active Learners" value={metrics?.active_learners || 0} icon={<Users className="w-8 h-8" />} />
        <MetricCard title="Published Courses" value={metrics?.courses_published || 0} icon={<BookOpen className="w-8 h-8" />} />
        <MetricCard title="Completion Rate" value={`${metrics?.avg_completion_rate || 0}%`} icon={<BarChart3 className="w-8 h-8" />} />
        <MetricCard title="At Risk" value={metrics?.at_risk_count || 0} icon={<AlertTriangle className="w-8 h-8" />} />
      </div>

      <Card>
        <CardTitle>Recent Activity</CardTitle>
        <div className="py-8 text-center text-text-muted text-sm">
          Activity feed will appear here as students interact with your courses.
        </div>
      </Card>
    </div>
  );
}
