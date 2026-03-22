"use client";

import { useEffect, useState } from "react";
import { CheckCircle, Circle, Milestone, Route } from "lucide-react";
import { Card, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Progress } from "@/components/ui/Progress";
import { apiGet, apiPost } from "@/lib/api";
import type { LearningPath } from "@/types";
import { cn } from "@/lib/utils";

export default function LearningPathPage() {
  const [paths, setPaths] = useState<LearningPath[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    apiGet<{ data: LearningPath[] }>("/learning-paths/my")
      .then((res) => setPaths(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const res = await apiPost<{ data: LearningPath }>("/learning-paths/generate", {
        goals: ["Full-stack development"],
        experience_level: "intermediate",
      });
      setPaths((prev) => [res.data, ...prev]);
    } catch {
      // Handle error
    } finally {
      setGenerating(false);
    }
  };

  if (loading) {
    return <div className="animate-pulse space-y-4"><div className="h-8 bg-gray-200 rounded w-64" /><div className="h-48 bg-gray-200 rounded-card" /></div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="page-title">My Learning Path</h1>
          <p className="text-text-muted mt-1">Your personalized learning journey</p>
        </div>
        <Button onClick={handleGenerate} loading={generating}>
          <Route className="w-4 h-4 mr-2" /> Generate New Path
        </Button>
      </div>

      {paths.length === 0 ? (
        <Card className="text-center py-12">
          <Route className="w-12 h-12 mx-auto mb-3 text-brand/30" />
          <p className="text-text-muted">No learning paths yet. Generate one to get started.</p>
        </Card>
      ) : (
        paths.map((path) => {
          const completed = path.nodes?.filter((n) => n.status === "completed").length || 0;
          const total = path.nodes?.length || 0;
          const pct = total > 0 ? (completed / total) * 100 : 0;

          return (
            <Card key={path.id}>
              <div className="flex items-start justify-between mb-4">
                <div>
                  <CardTitle>{path.title}</CardTitle>
                  {path.description && <p className="text-sm text-text-muted mt-1">{path.description}</p>}
                </div>
                {path.is_ai_generated && (
                  <span className="text-xs bg-brand/10 text-brand px-2 py-1 rounded-full">AI Generated</span>
                )}
              </div>

              <div className="flex items-center gap-3 mb-6">
                <Progress value={pct} className="flex-1" />
                <span className="text-sm text-text-muted">{completed}/{total} completed</span>
              </div>

              <div className="space-y-3">
                {(path.nodes || []).map((node, idx) => (
                  <div key={node.id} className="flex items-center gap-3">
                    <div className={cn(
                      "w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0",
                      node.status === "completed" ? "bg-success/10" : "bg-gray-100"
                    )}>
                      {node.status === "completed" ? (
                        <CheckCircle className="w-5 h-5 text-success" />
                      ) : node.is_milestone ? (
                        <Milestone className="w-5 h-5 text-warning" />
                      ) : (
                        <Circle className="w-5 h-5 text-text-muted" />
                      )}
                    </div>
                    <div className="flex-1">
                      <p className={cn("text-sm", node.status === "completed" ? "text-text-muted line-through" : "text-text-primary font-medium")}>
                        Step {idx + 1}
                        {node.is_milestone && " (Milestone)"}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          );
        })
      )}
    </div>
  );
}
