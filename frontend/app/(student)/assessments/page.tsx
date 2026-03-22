"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ClipboardList } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { apiGet } from "@/lib/api";
import type { Assessment } from "@/types";

export default function AssessmentsPage() {
  const [assessments, setAssessments] = useState<Assessment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<{ data: Assessment[] }>("/assessments")
      .then((res) => setAssessments(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="animate-pulse space-y-4"><div className="h-8 bg-gray-200 rounded w-48" />{[1,2,3].map(i => <div key={i} className="h-24 bg-gray-200 rounded-card" />)}</div>;
  }

  return (
    <div className="space-y-6">
      <h1 className="page-title">Assessments</h1>

      {assessments.length === 0 ? (
        <Card className="text-center py-12">
          <ClipboardList className="w-12 h-12 mx-auto mb-3 text-brand/30" />
          <p className="text-text-muted">No assessments available yet.</p>
        </Card>
      ) : (
        <div className="space-y-3">
          {assessments.map((a) => (
            <Link key={a.id} href={`/assessments/${a.id}`}>
              <Card className="hover:border-brand/30 transition-colors cursor-pointer">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-semibold text-text-primary">{a.title}</h3>
                    {a.description && <p className="text-sm text-text-muted mt-1">{a.description}</p>}
                    <div className="flex gap-2 mt-2">
                      <Badge variant="brand">{a.type}</Badge>
                      {a.time_limit_minutes && <Badge>Timed: {a.time_limit_minutes}m</Badge>}
                      <Badge>Pass: {a.passing_score}%</Badge>
                    </div>
                  </div>
                  <ClipboardList className="w-6 h-6 text-text-muted" />
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
