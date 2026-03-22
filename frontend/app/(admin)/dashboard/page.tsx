"use client";

import { useEffect, useState } from "react";
import { BookOpen, Brain, DollarSign, Users } from "lucide-react";
import { MetricCard } from "@/components/analytics/MetricCard";
import { Card, CardTitle } from "@/components/ui/Card";
import { apiGet } from "@/lib/api";

export default function AdminDashboard() {
  const [org, setOrg] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<{ data: any }>("/analytics/organization")
      .then((res) => setOrg(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="animate-pulse space-y-6"><div className="h-8 bg-gray-200 rounded w-48" /><div className="grid grid-cols-4 gap-4">{[1,2,3,4].map(i => <div key={i} className="h-28 bg-gray-200 rounded-card" />)}</div></div>;

  return (
    <div className="space-y-6">
      <h1 className="page-title">Admin Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard title="Total Users" value={org?.total_users || 0} icon={<Users className="w-8 h-8" />} />
        <MetricCard title="Total Courses" value={org?.total_courses || 0} icon={<BookOpen className="w-8 h-8" />} />
        <MetricCard title="Completion Rate" value={`${org?.avg_completion_rate || 0}%`} icon={<Brain className="w-8 h-8" />} />
        <MetricCard title="AI Cost" value={`$${org?.ai_cost_usd?.toFixed(2) || '0.00'}`} icon={<DollarSign className="w-8 h-8" />} />
      </div>
      <Card><CardTitle>System Health</CardTitle><p className="text-text-muted text-sm mt-2">All systems operational.</p></Card>
    </div>
  );
}
