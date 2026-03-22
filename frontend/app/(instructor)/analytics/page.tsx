"use client";

import { useEffect, useState } from "react";
import { MetricCard } from "@/components/analytics/MetricCard";
import { Card, CardTitle } from "@/components/ui/Card";
import { apiGet } from "@/lib/api";
import { BarChart3, Brain, DollarSign, Users } from "lucide-react";

export default function InstructorAnalyticsPage() {
  const [metrics, setMetrics] = useState<any>(null);
  const [aiUsage, setAiUsage] = useState<any>(null);

  useEffect(() => {
    apiGet<{ data: any }>("/analytics/dashboard").then(r => setMetrics(r.data)).catch(() => {});
    apiGet<{ data: any }>("/analytics/ai-usage").then(r => setAiUsage(r.data)).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="page-title">Analytics</h1>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard title="Total Enrollments" value={metrics?.total_enrollments || 0} icon={<Users className="w-8 h-8" />} />
        <MetricCard title="Completion Rate" value={`${metrics?.avg_completion_rate || 0}%`} icon={<BarChart3 className="w-8 h-8" />} />
        <MetricCard title="AI Conversations" value={aiUsage?.total_conversations || 0} icon={<Brain className="w-8 h-8" />} />
        <MetricCard title="AI Cost" value={`$${aiUsage?.total_cost_usd?.toFixed(2) || '0.00'}`} icon={<DollarSign className="w-8 h-8" />} />
      </div>
      <Card>
        <CardTitle>Detailed analytics coming soon</CardTitle>
        <p className="text-text-muted text-sm mt-2">Course-level funnels, video engagement heatmaps, and student cohort analysis.</p>
      </Card>
    </div>
  );
}
