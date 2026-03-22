"use client";

import { useEffect, useState } from "react";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { apiGet, apiPatch } from "@/lib/api";

export default function AdminSettingsPage() {
  const [config, setConfig] = useState<any>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<{ data: any }>("/admin/config/ai")
      .then((res) => setConfig(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="animate-pulse h-48 bg-gray-200 rounded-card" />;

  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="page-title">System Settings</h1>
      <Card>
        <CardTitle>AI Configuration</CardTitle>
        <div className="space-y-4 mt-4">
          <Input label="Tutor Model" value={config.tutor_model || "gpt-4o"} disabled />
          <Input label="Classification Model" value={config.classification_model || "gpt-4o-mini"} disabled />
          <Input label="Embedding Model" value={config.embedding_model || "text-embedding-3-small"} disabled />
          <Input label="Daily Cost Limit (USD)" value={config.daily_cost_limit_usd || 50} disabled />
          <Input label="Max Messages / Minute" value={config.max_messages_per_minute || 10} disabled />
          <p className="text-xs text-text-muted">AI configuration can be modified via the API.</p>
        </div>
      </Card>
    </div>
  );
}
