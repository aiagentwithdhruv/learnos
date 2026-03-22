"use client";

import { useState } from "react";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { useAuth } from "@/hooks/useAuth";
import { apiPatch } from "@/lib/api";

export default function ProfilePage() {
  const { user } = useAuth();
  const [name, setName] = useState(user?.display_name || "");
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    try {
      await apiPatch("/auth/me", { display_name: name });
    } catch {
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="page-title">Profile</h1>
      <Card>
        <CardTitle>Account Details</CardTitle>
        <div className="space-y-4 mt-4">
          <Input label="Name" value={name} onChange={(e) => setName(e.target.value)} />
          <Input label="Email" value={user?.email || ""} disabled />
          <Input label="Role" value={user?.role || ""} disabled />
          <Button onClick={handleSave} loading={saving}>Save Changes</Button>
        </div>
      </Card>
    </div>
  );
}
